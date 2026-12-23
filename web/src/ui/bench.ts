import type { BENCH, Report, StopReport } from '../engine/bench.ts';
import { h } from './dom.ts';

const CSS = `.bm-veil{position:fixed;inset:0;z-index:90;cursor:progress;touch-action:none}.bm-say{position:fixed;left:50%;bottom:22px;transform:translateX(-50%);z-index:91;background:var(--bg);border-radius:9px;padding:8px 14px;white-space:nowrap;font-variant-numeric:tabular-nums}
.bm{position:fixed;inset:0;z-index:92;overflow:auto;background:#14181df2;font-size:13px;-webkit-overflow-scrolling:touch}.bm>div{max-width:760px;margin:0 auto;padding:20px 14px 40px}.bm h2{font:500 21px/1.2 var(--serif)}.bm h3{font:500 16px var(--serif);margin:20px 0 6px}.bm p{color:var(--dim);overflow-wrap:anywhere;margin-top:5px}.bm-acts{display:flex;gap:10px;flex-wrap:wrap;margin:14px 0}.bm-acts button{background:#f2eee51a;border-radius:8px;padding:10px 15px;font-weight:600}.bm-acts .pri{background:var(--acc);color:#1b1712}
.bm table{border-collapse:collapse;width:100%;font-variant-numeric:tabular-nums}.bm th,.bm td{padding:5px 0 5px 7px;text-align:right;border-bottom:1px solid var(--line);vertical-align:baseline}.bm th{color:var(--dim);font-weight:500;font-size:11.5px}.bm th:first-child,.bm td:first-child{text-align:left;padding-left:0;overflow-wrap:anywhere}.bm tr.all td{font-weight:650;color:var(--acc)}.bm textarea{width:100%;height:180px;background:#0004;color:inherit;font:11px/1.4 ui-monospace,monospace;border:1px solid var(--line);border-radius:8px;margin-top:10px}`;
const ms = (v: number) => (v >= 99.95 ? String(Math.round(v)) : v.toFixed(1)), sec = (v: number) => (v ? (v / 1000).toFixed(2) + ' s' : 'never'), mb = (k: number) => (k / 1000).toFixed(k < 99500 ? 1 : 0);
const total = (r: Record<string, [number, number, number]>) => Object.values(r).reduce((s, x) => [s[0] + x[0], s[1] + x[1], s[2] + x[2]], [0, 0, 0]);

/** The whole report as plain text, for a message or a file. */
export function reportText(r: Report): string {
  const L = r.load, row = (s: StopReport) => [s.name.padEnd(26), ...s.frame.map((v) => ms(v).padStart(7)), '|', ms(s.cpu[0]).padStart(6), ms(s.cpu[1]).padStart(6), '|', s.gpu ? ms(s.gpu[0]).padStart(6) + ms(s.gpu[1]).padStart(7) : '     –      –', '|', String(s.draws).padStart(5), (s.ktris / 1000).toFixed(2).padStart(7), '|', s.parts.map((v) => v.toFixed(2).padStart(5)).join(' '), '|', `${s.px[0]}×${s.px[1]}`, s.wait == null ? '' : `wait ${s.wait} s`, s.loading ? `${s.loading} of ${s.n} frames loading` : ''].join(' ').trimEnd();
  const kinds = Object.entries(L.all).sort((a, b) => b[1][2] - a[1][2]).map(([k, v]) => { const f = L.first[k] ?? [0, 0, 0]; return `  ${k.padEnd(18)} ${String(f[0]).padStart(5)} ${mb(f[1]).padStart(7)} ${mb(f[2]).padStart(7)} | ${String(v[0]).padStart(5)} ${mb(v[1]).padStart(7)} ${mb(v[2]).padStart(7)}`; });
  return [`Benchmark of ${r.city} ${r.cityVersion}, commit ${r.commit}, ${r.at}`, `switches ${r.flags} · bench ${r.bench} · tier ${r.tier}`, r.device, `${r.screen} · about ${r.hz} Hz · ${r.ua}`, '',
    `First frame ${sec(L.firstFrame)}, loading screen lifted ${sec(L.lifted)}, first view complete ${sec(L.complete)}`,
    `Shader programs ${L.programsAtComplete} at the first view, ${L.programs} in all; ${L.shaderMsAtComplete} ms and ${L.shaderMs} ms in shader calls`, L.longest === null ? 'Main-thread tasks not reported by this browser' : `Longest main-thread task while loading ${L.longest} ms; blocked ${L.blocked} ms in all`, '',
    `Milliseconds                   p50     p95     p99   worst |    CPU    p95 |    GPU    p95 | draws  Mtris | tiles  live shad.  pict.`, ...r.stops.map(row), row(r.overall), row(r.between), '',
    ...(Object.keys(r.overall.passes).length ? ['GPU by scope, mean ms a frame: ' + Object.entries(r.overall.passes).map(([k, v]) => `${k} ${v}`).join(', '), ''] : []),
    'Requests, MB over the network, MB as sent: to the first view | whole run', ...kinds, ...(r.tiers.length > 1 ? ['', 'Tier and scale: ' + r.tiers.map(([t, q, s]) => `${t} s ${q} ${s}`).join(', ')] : []), ...(r.notes.length ? ['', ...r.notes] : [])].join('\n');
}

/** The strip that says where the flight is, and the report it ends on. */
export function showBench(B: NonNullable<typeof BENCH>) {
  document.head.append(h('style', {}, CSS)); const say = h('div', { class: 'bm-say' }, 'Benchmark: loading'), veil = h('div', { class: 'bm-veil' }); document.body.append(veil, say);
  B.onStep = (s) => { say.textContent = 'Benchmark: ' + s; }; B.onDone = (r) => { (B as any).text = reportText(r); veil.remove(); say.remove(); document.body.append(panel(r)); }; if (B.report) B.onDone(B.report);
}
function panel(r: Report) {
  const text = reportText(r), L = r.load, all = total(L.all), first = total(L.first), hasGpu = !!r.overall.gpu;
  const row = (s: StopReport, cls = '') => h('tr', { class: cls }, h('td', {}, s.name), ...s.frame.map((v) => h('td', {}, ms(v))), h('td', {}, ms(s.cpu[0])), hasGpu ? h('td', {}, s.gpu ? ms(s.gpu[0]) : '–') : null);
  const copy = h('button', { class: 'pri', onclick: async () => { try { await navigator.clipboard.writeText(text); copy.textContent = 'Copied'; } catch { const t = h('textarea', { readOnly: true }); t.value = text; acts.after(t); t.focus(); t.select(); copy.textContent = 'Select and copy'; } } }, 'Copy as text');
  const send = h('button', { onclick: async () => { send.disabled = true; send.textContent = 'Sending'; let s = 0; try { s = (await fetch('api/bench', { method: 'POST', headers: { 'content-type': 'application/json' }, body: JSON.stringify(r) })).status; } catch { /* offline */ } send.textContent = s === 200 ? 'Sent' : s === 404 ? 'This server keeps no reports' : s === 507 ? 'The server has no room left' : 'Not sent: try again'; send.disabled = s === 200 || s === 404 || s === 507; } }, 'Send to the server');
  const acts = h('div', { class: 'bm-acts' }, copy, send, h('button', { onclick: () => location.reload() }, 'Run again'));
  return h('section', { class: 'bm', 'aria-label': 'Benchmark report' }, h('div', {}, h('h2', {}, 'Benchmark'), h('p', {}, r.device), h('p', {}, `${r.city} ${r.cityVersion} · commit ${r.commit} · switches: ${r.flags} · bench: ${r.bench}`), ...r.notes.map((n) => h('p', {}, n)), acts,
    h('h3', {}, 'Frame time, ms'), h('table', {}, h('thead', {}, h('tr', {}, ...['', 'p50', 'p95', 'p99', 'worst', 'CPU', ...(hasGpu ? ['GPU'] : [])].map((t) => h('th', {}, t)))), h('tbody', {}, ...r.stops.map((s) => row(s)), row(r.overall, 'all'), row(r.between))),
    h('h3', {}, 'Loading'), h('table', {}, h('tbody', {}, ...([['First frame', sec(L.firstFrame)], ['Loading screen lifted', sec(L.lifted)], ['First view complete', sec(L.complete)], ['Longest task', L.longest === null ? '–' : L.longest + ' ms'], ['Shader programs', `${L.programsAtComplete}, then ${L.programs}`], ['Requests to the first view', `${first[0]}, ${mb(first[1])} MB`], ['Requests in all', `${all[0]}, ${mb(all[1])} MB`]] as const).map(([k, v]) => h('tr', {}, h('td', {}, k), h('td', {}, v))))),
    ...(r.tiers.length > 1 ? [h('h3', {}, 'Tier and scale'), h('p', {}, r.tiers.map(([t, q, s]) => `${t} s ${q} ${s}`).join(', '))] : [])));
}
