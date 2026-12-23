/**
 * Switches for performance work (docs/PERFORMANCE_PLAN.md). Each change to how the city loads or draws is made behind one, so
 * the old way and the new can be compared on the same page, on the same device, a moment apart.
 *
 *   ?perf=name,other        turn switches on for this visit
 *   ?perf=-name             turn one off that is on by default
 *   ?perf=name:value        give one a value (a number or a word)
 *   ?perf=none              every switch at its old behaviour, whatever its default
 *
 * A switch is declared where it is read: `flag('halfAo', false, 'ambient occlusion traced at a quarter of the pixels')`. The
 * default is what the page does with no ?perf; a switch whose new way has been chosen gets default true, and once nobody needs
 * the comparison its old branch and the switch are deleted. Read a switch once, at start-up or when the thing it governs is
 * built, never per frame.
 */
export interface Flag { name: string; def: boolean | number | string; value: boolean | number | string; note: string }
const asked = new Map<string, string>(); let none = false;
for (const part of (typeof location === 'undefined' ? '' : new URLSearchParams(location.search).get('perf') ?? '').split(',').map((s) => s.trim()).filter(Boolean)) {
  if (part === 'none') { none = true; continue; }
  const off = part.startsWith('-'), [name, value] = (off ? part.slice(1) : part).split(':'); asked.set(name!, off ? 'false' : value ?? 'true');
}
/** Every switch declared so far, for the benchmark's report and the switch list. */
export const FLAGS = new Map<string, Flag>();
/** The value of a switch: what ?perf asks, else `old` under ?perf=none, else `def`. `old` is the behaviour before the switch existed (false unless given). */
export function flag<T extends boolean | number | string>(name: string, def: T, note: string, old?: T): T {
  const was = FLAGS.get(name); if (was) return was.value as T;
  const a = asked.get(name); let value: boolean | number | string = none ? old ?? (typeof def === 'boolean' ? false : def) : def;
  if (a !== undefined) value = typeof def === 'boolean' ? a !== 'false' && a !== '0' : typeof def === 'number' ? (Number.isFinite(Number(a)) ? Number(a) : def) : a;
  FLAGS.set(name, { name, def, value, note }); return value as T;
}
/** The switches that differ from their defaults, as ?perf would name them: one line for a report. */
export function flagsLine(): string { return [...FLAGS.values()].filter((f) => f.value !== f.def).map((f) => (f.value === false ? '-' + f.name : f.value === true ? f.name : `${f.name}:${f.value}`)).join(',') || (none ? 'none' : 'defaults'); }
