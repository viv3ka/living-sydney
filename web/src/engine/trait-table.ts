/**
 * The trait table as the page carries it. shared/nature/trees.json stays whole, the record with a citation for every cell;
 * the page draws from its rows alone and never shows the citations, which are nine tenths of its bytes. web/vite.config.ts
 * hands the page this cut of the file at build time, so the two cannot drift, and tests/trees.test.ts checks that both
 * draw every row alike.
 */
/** Row columns the page neither draws nor shows: each cell's source, and the typical height (a tree's own is in its tile). */
const OMIT = new Set(['src', 'height']);

export function pageTable(table: { rows?: unknown[] | null }): { rows: unknown[] } {
  return { rows: (table.rows ?? []).map((r) => (r && typeof r === 'object' ? Object.fromEntries(Object.entries(r).filter(([k]) => !OMIT.has(k))) : r)) };
}
