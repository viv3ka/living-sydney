/**
 * How well a name answers what was typed in the search box. Case, accents and punctuation count for nothing, and a mark between two
 * letters may be typed as a space or left out: AC/DC Lane is found by "ac/dc la", "ac dc la" and "acdc la".
 */
const PLAIN = /^[a-z0-9 ]*$/, MARKS = /[^\p{L}\p{N} ]+/gu, tidy = (s: string) => s.replace(/ +/g, ' ').trim();
/** A name with its marks as spaces, and with them left out. */
function folds(s: string): [string, string] {
  const t = s.toLowerCase(); if (PLAIN.test(t)) return [t, t];   // most names, and a city has tens of thousands
  const u = t.normalize('NFD').replace(/\p{M}+/gu, '').replace(/\s+/g, ' '); return [tidy(u.replace(MARKS, ' ')), tidy(u.replace(MARKS, ''))];
}
const score = (t: string, q: string) => (!q ? 0 : t === q ? 5 : t.startsWith(q) ? 3 : t.includes(' ' + q) ? 2 : t.includes(q) ? 1 : 0);
/** Scores names against `typed`: 5 the whole name, 3 its start, 2 the start of a later word, 1 anywhere, 0 not at all. Null where nothing but marks was typed. */
export function matcher(typed: string): ((name: string) => number) | null {
  const [a, b] = folds(typed.trim()); if (!b) return null;
  return (name) => { const [s, t] = folds(name), w = score(s, a); return a === b && s === t ? w : Math.max(w, score(t, b)); };
}
/** The best match first and, of streets that match as well, the nearest the city's centre (`d`, metres): only two places of one name are shown. */
export const byMatch = (a: { w: number; d?: number }, b: { w: number; d?: number }) => b.w - a.w || (a.d ?? 0) - (b.d ?? 0);
