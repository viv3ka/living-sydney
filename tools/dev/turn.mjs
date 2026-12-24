/** One measurement at a time on a machine, bench.mjs's among them: two at once would time each other. The lock is the file bench.mjs uses; it names the process that holds it, and one left by a dead process is taken. */
import { readFileSync, rmSync, writeFileSync } from 'node:fs';
const LOCK = '/tmp/living-bench.lock', alive = (pid) => { try { process.kill(pid, 0); return true; } catch { return false; } }, sleep = (ms) => new Promise((r) => setTimeout(r, ms));
/** Settles once it is this process's turn, which it keeps until it ends. */
export async function turn() {
  for (let said = false; ; ) {
    try { writeFileSync(LOCK, String(process.pid), { flag: 'wx' }); process.on('exit', () => rmSync(LOCK, { force: true })); for (const s of ['SIGINT', 'SIGTERM']) process.on(s, () => process.exit(1)); return; } catch (e) { if (e.code !== 'EEXIST') throw e; }
    let pid = 0; try { pid = +readFileSync(LOCK, 'utf8'); } catch { continue; } if (pid && !alive(pid)) { rmSync(LOCK, { force: true }); continue; }
    if (!said) { console.error(`waiting for another measurement (process ${pid})`); said = true; } await sleep(1000);
  }
}
