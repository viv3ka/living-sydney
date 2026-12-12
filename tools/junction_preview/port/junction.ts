// A TypeScript port of build.py's junction(): the core, the kerb returns, the stubs and the footpath round them.
// Written to measure the TypeScript route (see docs/geowiki-tool/PREVIEW.md), not to be used: it covers one function of
// the generator, and checks itself against what the Python built for Yeo Street and Wycombe Road.
//   node tools/junction_preview/port/junction.ts CASE.json
import { readFileSync } from 'node:fs';

type V = [number, number];
const KERB_R = 5.0, RETURN_STEP = 15.0, FOOT = 3.0, MERGE = 25.0, NOSE_MAX = 40.0, OPPOSITE = 25 * Math.PI / 180;
const add = (a: V, b: V): V => [a[0] + b[0], a[1] + b[1]], sub = (a: V, b: V): V => [a[0] - b[0], a[1] - b[1]];
const mul = (a: V, k: number): V => [a[0] * k, a[1] * k], dot = (a: V, b: V) => a[0] * b[0] + a[1] * b[1];
const cross2 = (a: V, b: V) => a[0] * b[1] - a[1] * b[0], rot = (v: V): V => [-v[1], v[0]];
const norm = (v: V) => Math.hypot(v[0], v[1]), unit = (v: V): V => mul(v, 1 / norm(v));
const turn = (u: V, v: V) => Math.atan2(cross2(u, v), dot(u, v));
const pmod = (x: number, m: number) => ((x % m) + m) % m;
function meet(p: V, d: V, q: V, e: V): [V, number, number] {
  const den = cross2(d, e), s = cross2(sub(q, p), e) / den, u = cross2(sub(q, p), d) / den;
  return [add(p, mul(d, s)), s, u];
}

interface Arm { o: V; d: V; hl: number; hr: number; footL: number; footR: number; room: number; reach: number; id: string;
  L?: V; R?: V; coreL?: V; coreR?: V; used?: number }
type Tri = [V, V, V];
export class Out {
  t: Record<string, Tri[]> = { road: [], footpath: [] }; kerb: [V, V][] = [];
  tri(layer: string, a: V, b: V, c: V) { if (Math.abs(cross2(sub(b, a), sub(c, a))) > 1e-6) this.t[layer].push([a, b, c]); }
  quad(layer: string, a: V, b: V, c: V, d: V) { this.tri(layer, a, b, c); this.tri(layer, a, c, d); }
  wall(a: V, b: V) { if (norm(sub(b, a)) > 1e-4) this.kerb.push([a, b]); }
}

export function junction(node: V, arms: Arm[], out: Out, radius: Record<string, number> = {}): V[] {
  arms.sort((a, b) => { const f = (x: Arm) => { const p = sub(add(x.o, mul(x.d, MERGE)), node); return Math.atan2(p[1], p[0]); }; return f(a) - f(b); });
  const core: V[] = [];
  arms.forEach((a, k) => {
    const b = arms[(k + 1) % arms.length];
    const phi = pmod(turn(a.d, b.d), 2 * Math.PI) || 2 * Math.PI;
    const A = add(a.o, mul(rot(a.d), a.hl)), B = sub(b.o, mul(rot(b.d), b.hr));
    const fa = a.footL, fb = b.footR, Af = add(A, mul(rot(a.d), fa)), Bf = sub(B, mul(rot(b.d), fb));
    if (Math.abs(phi - Math.PI) < OPPOSITE) {
      a.L = a.coreL = A; b.R = b.coreR = B; core.push(...(norm(sub(A, B)) > 0.05 ? [A, B] : [A]));
      out.quad('footpath', A, Af, Bf, B); out.wall(A, B); return;
    }
    const [K, s, u] = meet(A, a.d, B, b.d);
    if (Math.max(s, u) > NOSE_MAX || Math.max(s - a.reach, u - b.reach) > 0 || Math.min(s, u) < -MERGE) {
      const far = Math.max(s, u) > NOSE_MAX;
      const Ka = add(A, mul(a.d, far ? 0 : Math.max(0, Math.min(s, a.reach)))), Kb = add(B, mul(b.d, far ? 0 : Math.max(0, Math.min(u, b.reach))));
      a.L = a.coreL = Ka; b.R = b.coreR = Kb; core.push(Ka, Kb); out.wall(Ka, Kb);
      out.quad('footpath', Ka, add(Ka, mul(rot(a.d), fa)), sub(Kb, mul(rot(b.d), fb)), Kb); return;
    }
    let Kf = meet(Af, a.d, Bf, b.d)[0];
    if (norm(sub(Kf, K)) > 2 * FOOT) Kf = add(K, mul(unit(sub(Kf, K)), 2 * FOOT));
    core.push(K); a.coreL = b.coreR = K; let arc: V[] = [K], r = 0, C: V = K;
    if (phi < Math.PI) {
      const R0 = radius[`${a.id}|${b.id.split('/').pop()}`] ?? KERB_R;
      const tl = Math.max(0, Math.min(R0 / Math.tan(phi / 2), a.room - s, b.room - u, a.reach - s, b.reach - u)); r = tl * Math.tan(phi / 2);
      if (tl > 0.3) {
        C = add(K, mul(unit(add(a.d, b.d)), r / Math.sin(phi / 2))); const Ta = add(K, mul(a.d, tl)), Tb = add(K, mul(b.d, tl));
        const n = Math.max(2, Math.ceil((Math.PI - phi) / (RETURN_STEP * Math.PI / 180)));
        const a0 = Math.atan2(Ta[1] - C[1], Ta[0] - C[0]), sweep = -(Math.PI - phi);
        arc = [Ta]; for (let i = 1; i < n; i++) arc.push(add(C, mul([Math.cos(a0 + sweep * i / n), Math.sin(a0 + sweep * i / n)], r))); arc.push(Tb);
        for (let i = 0; i + 1 < arc.length; i++) { out.tri('road', K, arc[i], arc[i + 1]); out.wall(arc[i], arc[i + 1]); }
      }
    }
    a.L = arc[0]; b.R = arc[arc.length - 1];
    if (arc.length > 1 && r >= Math.max(fa, fb)) {
      const inner = arc.map((p, i) => add(C, mul(sub(p, C), (r - (fa + (fb - fa) * i / (arc.length - 1))) / r)));
      for (let i = 0; i + 1 < arc.length; i++) out.quad('footpath', arc[i], arc[i + 1], inner[i + 1], inner[i]);
    } else {
      for (let i = 0; i + 1 < arc.length; i++) out.tri('footpath', Kf, arc[i], arc[i + 1]);
      out.tri('footpath', Kf, add(arc[0], mul(rot(a.d), fa)), arc[0]); out.tri('footpath', Kf, arc[arc.length - 1], sub(arc[arc.length - 1], mul(rot(b.d), fb)));
    }
  });
  for (const a of arms) {
    out.quad('road', a.coreR!, a.coreL!, a.L!, a.R!);
    a.used = Math.max(0, ...[a.L!, a.R!].map(p => dot(sub(p, a.o), a.d)));
  }
  if (core.length >= 3) for (let i = 1; i + 1 < core.length; i++) out.tri('road', core[0], core[i], core[i + 1]);   // the core is convex here: a fan, where the Python uses earcut
  return core;
}

if (process.argv[2]) {
  const c = JSON.parse(readFileSync(process.argv[2], 'utf8'));
  const fresh = () => c.arms.map((a: Arm) => ({ ...a }));
  const out = new Out(), arms = fresh(), core = junction(c.node, arms, out);
  const area = (ts: Tri[]) => ts.reduce((s, t) => s + Math.abs(cross2(sub(t[1], t[0]), sub(t[2], t[0]))) / 2, 0);
  const worst = Math.max(...core.map((p: V, i: number) => norm(sub(p, c.out.core[i]))),
    ...arms.map((a: Arm) => Math.max(norm(sub(a.L!, c.out.arms[a.id].L)), norm(sub(a.R!, c.out.arms[a.id].R)), Math.abs(a.used! - c.out.arms[a.id].used))));
  console.log(`road triangles ${out.t.road.length} (Python ${c.out.road.length}), road area ${area(out.t.road).toFixed(3)} m² (Python ${area(c.out.road).toFixed(3)}), footpath triangles ${out.t.footpath.length} (Python ${c.out.footpath}); largest difference in a point ${worst.toExponential(1)} m`);
  const N = 20000; let t = performance.now();
  for (let i = 0; i < N; i++) junction(c.node, fresh(), new Out(), { [`${c.arms[0].id}|x`]: 5 + (i % 7) });
  console.log(`junction(): ${((performance.now() - t) / N * 1000).toFixed(1)} µs a call`);
}
