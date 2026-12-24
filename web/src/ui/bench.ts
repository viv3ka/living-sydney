import type { BENCH, Report, StopReport } from '../engine/bench.ts';
import { FLAGS, type Flag } from '../engine/flags.ts';
import { h } from './dom.ts';

const CSS = `.bm-veil{position:fixed;inset:0;z-index:90;cursor:progress;touch-action:none}.bm-say{position:fixed;left:50%;bottom:22px;transform:translateX(-50%);z-index:91;background:var(--bg);border-radius:9px;padding:8px 14px;white-space:nowrap;font-variant-numeric:tabular-nums}
.bm{position:fixed;inset:0;z-index:92;overflow:auto;background:#14181df2;font-size:13px;-webkit-overflow-scrolling:touch}.bm>div{max-width:760px;margin:0 auto;padding:20px 14px 40px}.bm h2{font:500 21px/1.2 var(--serif)}.bm h3{font:500 16px var(--serif);margin:20px 0 6px}.bm p{color:var(--dim);overflow-wrap:anywhere;margin-top:5px}.bm p.big{color:var(--ink);font-size:15px;margin-top:9px}.bm-acts{display:flex;gap:10px;flex-wrap:wrap;margin:14px 0}.bm-acts button{background:#f2eee51a;border-radius:8px;padding:10px 15px;font-weight:600}.bm-acts .pri{background:var(--acc);color:#1b1712}
.bm table{border-collapse:collapse;width:100%;font-variant-numeric:tabular-nums}.bm th,.bm td{padding:5px 0 5px 7px;text-align:right;border-bottom:1px solid var(--line);vertical-align:baseline}.bm th{color:var(--dim);font-weight:500;font-size:11.5px}.bm th:first-child,.bm td:first-child{text-align:left;padding-left:0;overflow-wrap:anywhere}.bm tr.all td{font-weight:650;color:var(--acc)}.bm textarea{width:100%;height:180px;background:#0004;color:inherit;font:11px/1.4 ui-monospace,monospace;border:1px solid var(--line);border-radius:8px;margin-top:10px}
.bm-sw{display:grid;grid-template-columns:1fr auto;gap:2px 14px;align-items:center;padding:11px 0;border-bottom:1px solid var(--line);cursor:pointer}.bm-sw b{font-weight:600}.bm-sw b.moved{color:var(--acc)}.bm-sw span{grid-column:1;color:var(--dim)}.bm-sw input{grid-column:2;grid-row:1/3}.bm-sw input[type=checkbox]{width:22px;height:22px;accent-color:var(--acc)}.bm-sw input:not([type=checkbox]){width:90px;background:#0004;border:1px solid var(--line);border-radius:6px;padding:6px 8px;text-align:right}`;
const styled = () => { if (!document.getElementById('bm-css')) document.head.append(h('style', { id: 'bm-css' }, CSS)); };
const ms = (v: number) => (v >= 99.95 ? String(Math.round(v)) : v.toFixed(1)), or = (v: number | null | undefined) => (v == null ? '–' : ms(v)), sec = (v: number) => (v ? (v / 1000).toFixed(2) + ' s' : 'never'), mb = (k: number) => (k / 1000).toFixed(k < 99500 ? 1 : 0);
const total = (r: Record<string, [number, number, number]>) => Object.values(r).reduce((s, x) => [s[0] + x[0], s[1] + x[1], s[2] + x[2]], [0, 0, 0]);
/** Whether frames came as often as the display takes them, all but one in twenty: their interval then tells of the display, not of the city. */
export const pinned = (s: StopReport, hz: number) => Math.abs(s.frame[0] - 1000 / hz) < 0.06 * (1000 / hz) && s.frame[1] < 1.2 * (1000 / hz);
const gpuSays = (r: Report) => (r.gpuTimes === 'none' ? 'GPU time unavailable in this browser.' : r.gpuTimes === 'frame' ? 'GPU time here is for whole frames only, and reads high.' : '');
const headline = (r: Report) => { const o = r.overall, held = r.stops.filter((s) => pinned(s, r.hz)).length, cost = `A frame takes ${ms(o.cpu[0])} ms of CPU${r.gpuTimes === 'passes' && o.gpu ? `, ${ms(o.gpu[0])} ms of GPU` : ''}${o.flat == null ? '' : ` and ${ms(o.flat)} ms at full speed`}.`; return held ? `${held === r.stops.length ? 'Held at' : `Held at ${held} of ${r.stops.length} stops at`} the display’s ${r.hz} Hz. ${cost}` : `${ms(o.frame[0])} ms between frames on a ${r.hz} Hz display. ${cost}`; };

/** The whole report as plain text, for a message or a file. */
export function reportText(r: Report): string {
  const L = r.load, row = (s: StopReport) => [s.name.slice(0, 26).padEnd(26), ms(s.cpu[0]).padStart(6), ms(s.cpu[1]).padStart(6), '|', or(s.flat).padStart(6), '|', or(s.gpu?.[0]).padStart(6), or(s.gpu?.[1]).padStart(6), '|', ...s.frame.map((v) => ms(v).padStart(7)), pinned(s, r.hz) ? 'held' : '    ', '|', String(s.draws).padStart(5), (s.ktris / 1000).toFixed(2).padStart(7), '|', s.parts.map((v) => v.toFixed(2).padStart(5)).join(' '), '|', `${s.px[0]}×${s.px[1]}`, s.wait == null ? '' : `wait ${s.wait} s`, s.loading ? `${s.loading} of ${s.n} frames loading` : ''].join(' ').trimEnd();
  const kinds = Object.entries(L.all).sort((a, b) => b[1][2] - a[1][2]).map(([k, v]) => { const f = L.first[k] ?? [0, 0, 0]; return `  ${k.padEnd(18)} ${String(f[0]).padStart(5)} ${mb(f[1]).padStart(7)} ${mb(f[2]).padStart(7)} | ${String(v[0]).padStart(5)} ${mb(v[1]).padStart(7)} ${mb(v[2]).padStart(7)}`; });
  return [`Benchmark of ${r.city} ${r.cityVersion}, commit ${r.commit}, ${r.at}`, `switches ${r.flags} · bench ${r.bench} · tier ${r.tier}`, r.device, `${r.screen} · ${r.hz} Hz · ${r.ua}`, '', headline(r), ...[gpuSays(r)].filter(Boolean), '',
    `First frame ${sec(L.firstFrame)}, loading screen lifted ${sec(L.lifted)}, first view complete ${sec(L.complete)}`,
    `Shader programs ${L.programsAtComplete} at the first view, ${L.programs} in all; ${L.shaderMsAtComplete} ms and ${L.shaderMs} ms in shader calls`, L.longest === null ? 'Main-thread tasks not reported by this browser' : `Longest main-thread task while loading ${L.longest} ms; blocked ${L.blocked} ms in all`, '',
    `Milliseconds                  CPU    p95 |   full |    GPU    p95 | between    p95     p99   worst      | draws  Mtris | tiles  live shad.  pict.`, ...r.stops.map(row), row(r.overall), row(r.between), '',
    ...(Object.keys(r.overall.passes).length ? ['GPU by scope, mean ms a frame: ' + Object.entries(r.overall.passes).map(([k, v]) => `${k} ${v}`).join(', '), ''] : []),
    'Requests, MB over the network, MB as sent: to the first view | whole run', ...kinds, ...(r.tiers.length > 1 ? ['', 'Tier and scale: ' + r.tiers.map(([t, q, s]) => `${t} s ${q} ${s}`).join(', ')] : []), ...(r.notes.length ? ['', ...r.notes] : [])].join('\n');
}

/** The strip that says where the flight is, and the report it ends on. */
export function showBench(B: NonNullable<typeof BENCH>) {
  styled(); const say = h('div', { class: 'bm-say' }, 'Benchmark: loading'), veil = h('div', { class: 'bm-veil' }); document.body.append(veil, say);
  B.onStep = (s) => { say.textContent = 'Benchmark: ' + s; }; B.onDone = (r) => { (B as any).text = reportText(r); veil.remove(); say.remove(); document.body.append(panel(r)); }; if (B.report) B.onDone(B.report);
}
function panel(r: Report) {
  const text = reportText(r), L = r.load, all = total(L.all), first = total(L.first), held = pinned(r.overall, r.hz), gpu = r.gpuTimes === 'passes', G = gpu ? ['GPU'] : [];
  // where the display sets the interval, what a frame costs comes first and the interval's worst last
  const head = held ? ['', 'CPU', 'p95', ...G, 'full speed', 'worst gap'] : ['', 'p50', 'p95', 'p99', 'worst', 'CPU', ...G, 'full speed'], cells = (s: StopReport) => { const g = gpu ? [or(s.gpu?.[0])] : []; return held ? [ms(s.cpu[0]), ms(s.cpu[1]), ...g, or(s.flat), ms(s.frame[3])] : [...s.frame.map(ms), ms(s.cpu[0]), ...g, or(s.flat)]; };
  const row = (s: StopReport, cls = '') => h('tr', { class: cls }, h('td', {}, s.name), ...cells(s).map((v) => h('td', {}, v)));
  const copy = h('button', { class: 'pri', onclick: async () => { try { await navigator.clipboard.writeText(text); copy.textContent = 'Copied'; } catch { const t = h('textarea', { readOnly: true }); t.value = text; acts.after(t); t.focus(); t.select(); copy.textContent = 'Select and copy'; } } }, 'Copy as text');
  const send = h('button', { onclick: async () => { send.disabled = true; send.textContent = 'Sending'; let s = 0; try { s = (await fetch('api/bench', { method: 'POST', headers: { 'content-type': 'application/json' }, body: JSON.stringify(r) })).status; } catch { /* offline */ } send.textContent = s === 200 ? 'Sent' : s === 404 ? 'This server keeps no reports' : s === 507 ? 'The server has no room left' : 'Not sent: try again'; send.disabled = s === 200 || s === 404 || s === 507; } }, 'Send to the server');
  const acts = h('div', { class: 'bm-acts' }, copy, send, h('button', { onclick: () => location.reload() }, 'Run again'), h('button', { onclick: () => showSwitches() }, 'Switches'));
  return h('section', { class: 'bm', 'aria-label': 'Benchmark report' }, h('div', {}, h('h2', {}, 'Benchmark'), h('p', { class: 'big' }, headline(r)), gpuSays(r) ? h('p', {}, gpuSays(r)) : null, h('p', {}, r.device), h('p', {}, `${r.city} ${r.cityVersion} · commit ${r.commit} · switches: ${r.flags} · bench: ${r.bench}`), ...r.notes.map((n) => h('p', {}, n)), acts,
    h('h3', {}, held ? 'What a frame costs, ms' : 'Frame time, ms'), h('table', {}, h('thead', {}, h('tr', {}, ...head.map((t) => h('th', {}, t)))), h('tbody', {}, ...r.stops.map((s) => row(s)), row(r.overall, 'all'), row(r.between))),
    h('h3', {}, 'Loading'), h('table', {}, h('tbody', {}, ...([['First frame', sec(L.firstFrame)], ['Loading screen lifted', sec(L.lifted)], ['First view complete', sec(L.complete)], ['Longest task', L.longest === null ? '–' : L.longest + ' ms'], ['Shader programs', `${L.programsAtComplete}, then ${L.programs}`], ['Requests to the first view', `${first[0]}, ${mb(first[1])} MB`], ['Requests in all', `${all[0]}, ${mb(all[1])} MB`]] as const).map(([k, v]) => h('tr', {}, h('td', {}, k), h('td', {}, v))))),
    ...(r.tiers.length > 1 ? [h('h3', {}, 'Tier and scale'), h('p', {}, r.tiers.map(([t, q, s]) => `${t} s ${q} ${s}`).join(', '))] : [])));
}

/** Every switch declared (engine/flags.ts), to set and reload with: at ?perf=? and from the report. Ones declared by code that
 *  loads later join the list as they come. */
export function showSwitches() {
  styled(); const chosen = new Map<string, Flag['value']>(), list = h('div'), shown = new Map<string, () => void>();
  const add = () => { for (const f of FLAGS.values()) {
    if (shown.has(f.name)) continue; const name = h('b', {}, f.name), set = (v: Flag['value']) => { chosen.set(f.name, v); name.classList.toggle('moved', v !== f.def); }, box = typeof f.def === 'boolean', inp = h('input', { type: box ? 'checkbox' : typeof f.def === 'number' ? 'number' : 'text' }); if (typeof f.def === 'number') inp.step = 'any';
    const put = (v: Flag['value']) => { if (box) inp.checked = v as boolean; else inp.value = String(v); set(v); }; inp.addEventListener('input', () => set(box ? inp.checked : typeof f.def === 'number' ? (Number.isFinite(inp.valueAsNumber) ? inp.valueAsNumber : f.def) : inp.value.trim() || f.def)); put(f.value); shown.set(f.name, () => put(f.def));
    list.append(h('label', { class: 'bm-sw' }, name, inp, h('span', {}, `${f.note} (${box ? (f.def ? 'on' : 'off') : f.def} by default)`)));
  } };
  const go = (perf: string, bench: string | null) => { const q = new URLSearchParams(location.search); q.delete('perf'); q.delete('bench'); const rest = q.toString(), to = [rest, bench === null ? '' : 'bench' + (bench ? '=' + bench : ''), perf ? 'perf=' + perf : ''].filter(Boolean).join('&'), url = location.pathname + (to ? '?' + to : '') + location.hash; if (url === location.pathname + location.search + location.hash) location.reload(); else { history.replaceState(null, '', url); location.reload(); } };
  const line = () => [...chosen].filter(([k, v]) => v !== FLAGS.get(k)!.def).map(([k, v]) => (v === false ? '-' + k : v === true ? k : `${k}:${encodeURIComponent(v)}`)).join(','), bench = new URLSearchParams(location.search).get('bench');
  const el = h('section', { class: 'bm', 'aria-label': 'Switches' }, h('div', {}, h('h2', {}, 'Switches'), h('div', { class: 'bm-acts' }, h('button', { class: 'pri', onclick: () => go(line(), null) }, 'Open the city'), h('button', { onclick: () => go(line(), bench ?? '') }, 'Run the benchmark'), h('button', { onclick: () => shown.forEach((f) => f()) }, 'Defaults'), h('button', { onclick: () => go('none', null) }, 'As before this work'), h('button', { onclick: () => el.remove() }, 'Close')), list));
  add(); const more = setInterval(() => (el.isConnected ? add() : clearInterval(more)), 500); document.body.append(el);
}
