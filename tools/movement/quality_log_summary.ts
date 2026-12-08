/** What a day's log of Melbourne's three count portals shows (tools/movement/quality_log.ts writes it): whether a first look
 *  at an hour is ever short of what the hour comes to hold, and for how long; whether an hour's sum ever falls after it was
 *  first seen; how far the pedestrian counters run behind one another; how the pedestrian table empties and fills again; how
 *  often an answer is empty or fails; and how the count lines and Casey's channels fill an hour. Workstream Q, the fifth
 *  review. Reads the log only.
 *
 *    npx tsx tools/movement/quality_log_summary.ts [.geo/quality-log/log.jsonl]
 */
import { readFileSync } from 'node:fs';

const MIN = 60e3, H = 60 * MIN;
const file = process.argv[2] ?? '.geo/quality-log/log.jsonl';
const log = readFileSync(file, 'utf8').split('\n').filter(Boolean).map((l) => JSON.parse(l));
const of = (feed: string) => log.filter((o) => o.feed === feed).sort((a, b) => a.t - b.t);
const P = of('pedestrians'), L = of('lines'), C = of('casey');
// the city's clock (AEDT, +11, through the whole log)
const clock = (t: number) => { const d = new Date(t + 11 * H); return `${String(d.getUTCDate()).padStart(2, '0')}/${String(d.getUTCMonth() + 1).padStart(2, '0')} ${String(d.getUTCHours()).padStart(2, '0')}:${String(d.getUTCMinutes()).padStart(2, '0')}`; };
const q = (xs: number[], p: number) => { if (!xs.length) return NaN; const s = [...xs].sort((a, b) => a - b); return s[Math.min(s.length - 1, Math.floor(p * s.length))]; };
const mins = (ms: number) => Math.round(ms / MIN);
const say = (s = '') => console.log(s);

say(`# The day's log, ${file}`);
say(`${P.length} pedestrian polls, ${L.length} count-line polls, ${C.length} Casey polls; ${log.length ? `${clock(log[0].t)} to ${clock(log[log.length - 1].t)}` : 'empty'} (Melbourne time)`);

// ---- every request: answered, empty, failed, how long -------------------------------------------------------------------
say('\n## Requests');
for (const [name, polls] of [['pedestrians', P], ['lines', L], ['casey', C]] as [string, any[]][]) {
  const by = new Map<string, any[]>();
  for (const o of polls) for (const r of o.reqs) by.set(r.name, [...(by.get(r.name) ?? []), { ...r, at: o.t }]);
  for (const [r, xs] of by) {
    const ok = xs.filter((x) => x.ok && x.n > 0), empty = xs.filter((x) => x.ok && x.n === 0), failed = xs.filter((x) => !x.ok), ms = xs.filter((x) => x.ok).map((x) => x.ms);
    say(`- ${name} ${r}: ${xs.length} asked, ${ok.length} answered, ${empty.length} empty${empty.length ? ` (${empty.slice(0, 6).map((x) => clock(x.at)).join(', ')}${empty.length > 6 ? ', …' : ''})` : ''}, ${failed.length} failed${failed.length ? ` (${[...new Set(failed.map((x) => `${x.status ?? ''} ${x.error ?? ''}`.trim()))].slice(0, 3).join('; ')})` : ''}; ${q(ms, 0.5)} ms median, ${q(ms, 0.95)} at 95%, ${Math.max(0, ...ms)} longest`);
  }
}

// ---- the pedestrian table -------------------------------------------------------------------------------------------------
say('\n## Pedestrian counters');
// batches: the table's newest minute, and when each was first seen
const batches: { at: number; newest: number }[] = [];
for (const o of P) { const n = o.newest ? Date.parse(o.newest) : NaN; if (Number.isFinite(n) && (!batches.length || n !== batches[batches.length - 1].newest)) batches.push({ at: o.t, newest: n }); }
// the first was there before the log began: when it came is not known
const behind = batches.slice(1).map((b) => mins(b.at - b.newest)), apart = batches.slice(2).map((b, i) => mins(b.at - batches[i + 1].at));
say(`- Batches: ${batches.length} newest minutes seen; first seen ${q(behind, 0.5)} minutes after the minute (${Math.min(...behind)} to ${Math.max(...behind)}); ${q(apart, 0.5)} minutes apart (${Math.min(...apart)} to ${Math.max(...apart)}). The newest minute went back ${batches.slice(1).filter((b, i) => b.newest < batches[i].newest).length} times.`);

// the table's span, and its emptying
const span = P.filter((o) => o.alive).map((o) => ({ at: o.t, n: o.alive.length, rows: o.alive.reduce((s: number, a: any[]) => s + (a[3] || 0), 0), oldest: Math.min(...o.alive.map((a: any[]) => Date.parse(a[2])).filter(Number.isFinite)), newest: o.newest ? Date.parse(o.newest) : NaN }));
const hours = span.filter((s) => s.n).map((s) => (s.newest - s.oldest) / H);
say(`- The table: ${q(span.map((s) => s.n), 0.5)} counters (${Math.min(...span.map((s) => s.n))} to ${Math.max(...span.map((s) => s.n))}); it held ${q(hours, 0.5).toFixed(1)} hours (${Math.min(...hours).toFixed(1)} to ${Math.max(...hours).toFixed(1)}), ${q(span.map((s) => s.rows), 0.5)} rows at the median.`);
let low: typeof span = [];
const episodes: string[] = [];
for (let i = 0; i < span.length; i++) {
  const s = span[i], prev = span[i - 1];
  const draining = !s.n || (prev && s.rows < prev.rows * 0.5);
  if (draining) low.push(s);
  if (low.length && (!draining || i === span.length - 1)) {
    const a = low[0], b = s;
    episodes.push(`${clock(a.at)} to ${clock(b.at)}: ${low.map((x) => `${x.n} counters, ${x.rows} rows`).join(' → ')}; then ${s.n} counters, ${s.rows} rows, oldest minute ${Number.isFinite(s.oldest) ? clock(s.oldest) : '-'}`);
    low = [];
  }
}
say(`- Emptying (an answer with no counter, or half the rows gone since the poll before): ${episodes.length ? '' : 'none'}`);
for (const e of episodes) say(`  - ${e}`);

// counters behind the rest: each counter's newest minute against the table's newest
const lag: number[] = [], silent = new Map<number, number>(), behindBy = new Map<number, number[]>();
for (const o of P) {
  if (!o.alive?.length || !o.newest) continue;
  const n = Date.parse(o.newest);
  for (const [id, last] of o.alive) {
    const d = mins(n - Date.parse(last));
    if (d > 120) { silent.set(id, (silent.get(id) ?? 0) + 1); continue; }
    lag.push(d); behindBy.set(id, [...(behindBy.get(id) ?? []), d]);
  }
}
const share = (f: (d: number) => boolean) => `${Math.round((100 * lag.filter(f).length) / Math.max(1, lag.length))}%`;
const slow = [...behindBy].map(([id, ds]) => [id, q(ds, 0.5), Math.max(...ds)] as [number, number, number]).filter(([, m]) => m >= 10).sort((a, b) => b[1] - a[1]);
say(`- Counters behind the newest minute (within two hours of it): ${share((d) => d === 0)} at it, ${share((d) => d <= 5)} within 5 minutes, ${share((d) => d <= 15)} within 15, ${share((d) => d > 30)} more than 30; ${slow.length} counters 10 minutes or more behind at the median${slow.length ? ` (${slow.slice(0, 8).map(([id, m, x]) => `${id}: ${m}, at most ${x}`).join('; ')})` : ''}. Two hours or more behind at some poll: ${silent.size} counters.`);

// each hour's looks: as the newest hour, as the hour shown, as the hour before
interface Look { at: number; role: string; sum: number; by: Map<number, { n: number; rows: number; first: number; last: number }> }
const looks = new Map<number, Look[]>();
for (const o of P) for (const h of o.hours ?? []) {
  if (h.failed) continue;
  const at = Date.parse(h.from);
  looks.set(at, [...(looks.get(at) ?? []), { at: o.t, role: h.name, sum: h.sum, by: new Map(h.by.map((c: any[]) => [c[0], { n: c[1], rows: c[4], first: c[5], last: c[6] }])) }]);
}
let firstShort = 0, firstJudged = 0; const shortBy: string[] = [], falls: string[] = [], counterFalls: string[] = [], twice: string[] = [];
for (const [at, ls] of [...looks].sort((a, b) => a[0] - b[0])) {
  const final = ls[ls.length - 1], shown = ls.find((l) => l.role === 'shown');
  if (shown && ls.indexOf(shown) < ls.length - 1) {
    firstJudged++;
    if (shown.sum < final.sum) {
      firstShort++;
      const whole = ls.find((l) => l.at >= shown.at && l.sum >= final.sum)!;
      const fewer = [...final.by].filter(([id, c]) => (shown.by.get(id)?.n ?? 0) < c.n).length;
      shortBy.push(`${clock(at)}: first shown ${clock(shown.at)} at ${shown.sum} of ${final.sum} (${((100 * shown.sum) / final.sum).toFixed(1)}%), ${fewer} counters short; whole at ${clock(whole.at)}, ${mins(whole.at - shown.at)} minutes later`);
    }
  }
  for (let i = 1; i < ls.length; i++) {
    const a = ls[i - 1], b = ls[i];
    if (b.sum < a.sum) falls.push(`${clock(at)}: ${a.sum} (${a.role}, ${clock(a.at)}) to ${b.sum} (${b.role}, ${clock(b.at)}), ${a.sum - b.sum} fewer`);
    for (const [id, c] of a.by) { const d = b.by.get(id); if (!d || d.n < c.n) counterFalls.push(`${clock(at)} counter ${id}: ${c.n} to ${d?.n ?? 'none'} (${clock(b.at)})`); }
  }
  for (const [id, c] of final.by) if (c.first != null && c.last != null && c.rows > c.last - c.first + 1) twice.push(`${clock(at)} counter ${id}: ${c.rows} rows in minutes ${c.first} to ${c.last}`);
}
say(`- First looks: of ${firstJudged} hours first shown and looked at again, ${firstShort} were short when first shown.`);
for (const s of shortBy.slice(0, 20)) say(`  - ${s}`);
if (shortBy.length > 20) say(`  - … ${shortBy.length - 20} more`);
say(`- An hour's sum falling between looks: ${falls.length}${falls.length ? '' : ' times'}`);
for (const s of falls.slice(0, 20)) say(`  - ${s}`);
say(`- A counter's count for an hour falling between looks: ${counterFalls.length}${counterFalls.length ? `, e.g. ${counterFalls.slice(0, 5).join('; ')}` : ''}`);
say(`- A counter with more rows than minutes in an hour (minutes loaded twice): ${twice.length}${twice.length ? `, e.g. ${twice.slice(0, 5).join('; ')}` : ''}`);

// ---- the count lines ------------------------------------------------------------------------------------------------------
say('\n## Count lines');
const named: { at: number; hour: number }[] = [];
for (const o of L) { const n = o.newest ? Date.parse(o.newest) : NaN; if (Number.isFinite(n) && (!named.length || n !== named[named.length - 1].hour)) named.push({ at: o.t, hour: n }); }
const late = named.slice(1).map((x) => mins(x.at - (x.hour + H)));
say(`- The newest hour: ${named.length} named; first named ${q(late, 0.5)} minutes after it ended (${Math.min(...late)} to ${Math.max(...late)}).`);
const lineLooks = new Map<number, { at: number; role: string; lines: number; rows: number; by: Map<string, number> }[]>();
for (const o of L) for (const h of o.hours ?? []) {
  if (!h.rows) continue;
  const at = Date.parse(h.from), by = new Map<string, number>();
  for (const [id, w, c, e] of h.rows) by.set(id, (w ?? 0) + (c ?? 0) + (e ?? 0));
  lineLooks.set(at, [...(lineLooks.get(at) ?? []), { at: o.t, role: h.name, lines: by.size, rows: h.rows.length, by }]);
}
let lShort = 0, lJudged = 0, lDup = 0; const lShortBy: string[] = [], lFalls: string[] = [];
for (const [at, ls] of [...lineLooks].sort((a, b) => a[0] - b[0])) {
  ls.sort((a, b) => a.at - b.at);
  const final = ls[ls.length - 1], first = ls.find((l) => l.role === 'newest');
  for (const l of ls) if (l.rows > l.lines) lDup++;
  if (first && ls.indexOf(first) < ls.length - 1) {
    lJudged++;
    if (first.lines < final.lines) { lShort++; const whole = ls.find((l) => l.at >= first.at && l.lines >= final.lines)!; lShortBy.push(`${clock(at)}: first ${clock(first.at)} with ${first.lines} lines of ${final.lines}; whole at ${clock(whole.at)}, ${mins(whole.at - first.at)} minutes later`); }
  }
  for (let i = 1; i < ls.length; i++) { const a = ls[i - 1], b = ls[i]; if (b.lines < a.lines) lFalls.push(`${clock(at)}: ${a.lines} lines (${clock(a.at)}) to ${b.lines} (${clock(b.at)})`); for (const [id, n] of a.by) { const m = b.by.get(id); if (m != null && m < n) lFalls.push(`${clock(at)} line ${id}: ${n} to ${m} (${clock(b.at)})`); } }
}
say(`- First looks: of ${lJudged} hours first named and looked at again, ${lShort} held fewer lines when first named.`);
for (const s of lShortBy.slice(0, 15)) say(`  - ${s}`);
say(`- Lines or a line's count falling between looks: ${lFalls.length}${lFalls.length ? `, e.g. ${lFalls.slice(0, 5).join('; ')}` : ''}. Looks with a line answered twice: ${lDup}.`);
const alive = L.filter((o) => o.alive).map((o) => o.alive.length);
say(`- Lines alive over the eight days before: ${q(alive, 0.5)} (${Math.min(...alive)} to ${Math.max(...alive)}).`);

// ---- Casey ----------------------------------------------------------------------------------------------------------------
say("\n## Casey's channels");
const land = new Map<string, number>(), changed: string[] = [], lastSeen = new Map<string, string>();
const perHour = new Map<number, { at: number; n: number }[]>();
for (const o of C) {
  if (!o.rows) continue;
  const active = new Map<number, Set<string>>();
  for (const [id, d, label, v] of o.rows) {
    const t = Date.parse(d), key = `${id}|${t}`, val = `${label}:${v}`;
    if (!land.has(key)) land.set(key, o.t);
    const was = lastSeen.get(key); if (was != null && was !== val) changed.push(`${id} ${clock(t)}: ${was} to ${val} (${clock(o.t)})`);
    lastSeen.set(key, val);
    if (label === 'Active' && v != null) { const s = active.get(t) ?? new Set(); s.add(id); active.set(t, s); }
  }
  for (const [t, s] of active) perHour.set(t, [...(perHour.get(t) ?? []), { at: o.t, n: s.size }]);
}
const firstPoll = C.length ? C[0].t : 0;
const lags = [...land].filter(([, at]) => at > firstPoll).map(([k, at]) => mins(at - (+k.split('|')[1] + H)));
say(lags.length ? `- A channel's row for an hour lands ${q(lags, 0.5)} minutes after the hour ends at the median (${q(lags, 0.1)} to ${q(lags, 0.9)} for the middle 80%, ${Math.min(...lags)} to ${Math.max(...lags)} in all; seen at 15-minute polls).` : "- No channel's row landed after the first poll.");
const fill = [...perHour].filter(([t]) => t > firstPoll).sort((a, b) => a[0] - b[0]).slice(-12).map(([t, xs]) => `${clock(t).slice(6)} ${xs.map((x) => x.n).join('→')}`);
say(`- Channels with an Active row for an hour, poll by poll (the last twelve hours): ${fill.length ? fill.join(' | ') : 'none yet'}`);
say(`- Rows changed after they landed (label or count): ${changed.length}${changed.length ? `, e.g. ${changed.slice(0, 5).join('; ')}` : ''}`);
