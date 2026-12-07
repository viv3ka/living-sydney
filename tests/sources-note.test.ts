// The Sources panel and a source's `note` (workstream R, after wave 1): words on a source that answers while its data is
// impaired or missing, folded and unfolded, and the server giving the health as it is.
import { describe, expect, it } from 'vitest';
import { readFileSync } from 'node:fs';
import { healthWords } from '../web/src/ui/sources.ts';

const NOTE = 'Impaired since 2 pm on 18 November: the hour from 7 pm held 9% of the usual count, too little to be true. Each line shows its usual for the hour, not a count, until three hours running hold at least 40% of the usual.';

describe('the Sources panel, for a source whose data is impaired while it answers', () => {
  it('marks the folded row with a word that is neither ok nor an error, and gives the note beside the state unfolded', () => {
    expect(healthWords('ok', { note: NOTE })).toEqual({ flag: 'impaired', status: `ok. ${NOTE}` });
  });
  it('says missing for a note that says so', () => {
    expect(healthWords('ok', { note: 'Missing since 9 am: no hour has come for six hours.' }).flag).toBe('missing');
  });
  it('says nothing more of a source with no note, and an error as before', () => {
    expect(healthWords('ok', {})).toEqual({ flag: null, status: 'ok' });
    expect(healthWords('ok', null)).toEqual({ flag: null, status: 'ok' });
    expect(healthWords('error', { error: 'HTTP 503' })).toEqual({ flag: null, status: 'error: HTTP 503' });
  });
  it('keeps the error and the last note apart when a source with a note then fails', () => {
    expect(healthWords('stale', { error: 'fetch failed', note: NOTE })).toEqual({ flag: 'impaired', status: `stale: fetch failed. ${NOTE}` });
  });
  it('is fed the health as it is: the server no longer puts the note in `error`', () => {
    const main = readFileSync(new URL('../server/src/main.ts', import.meta.url), 'utf8');
    expect(main).not.toMatch(/error:\s*h\.note/);
    expect(main).toMatch(/health: h \?\? null/);
  });
});
