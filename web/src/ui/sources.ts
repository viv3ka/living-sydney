import type { SourceHealth } from '../../../shared/model.ts';

/** What the Sources panel says of a source's health. A source can answer every poll while its data is impaired or missing
 *  (a feed of counts at a twelfth of its usual: shared/movement/quality.ts); the adapter says so in `note`, and the server
 *  keeps it while the source succeeds. Folded, the row then carries `flag`, a word beside its age that is neither an error's
 *  nor ok's; unfolded, the Status line gives the state, any error, and the note in full. */
export interface HealthWords {
  /** 'impaired' or 'missing' while a note stands, else null */
  flag: 'impaired' | 'missing' | null;
  /** the unfolded Status line */
  status: string;
}

export function healthWords(state: string, h: Pick<SourceHealth, 'error' | 'note'> | null | undefined): HealthWords {
  const note = h?.note?.trim() || null, flag = note ? (/^missing\b/i.test(note) ? 'missing' : 'impaired') : null;
  const head = h?.error ? `${state}: ${h.error}` : state;
  return { flag, status: note ? `${head.replace(/[.\s]+$/, '')}. ${note}` : head };
}
