/**
 * Reduced meshes: fewer triangles on the same corners. The edge whose loss moves the surface least goes first, its one end carried to
 * the other, for as long as the surface stays within what is allowed of where it was (Garland and Heckbert's quadric error, done in
 * passes over independent edges as meshoptimizer does). Written here because that library is WebAssembly, which the page's security policy does not run.
 */
/** the most a pass may leave undone of the triangles before it, for another to be worth it */ const GAIN = 0.98;

/** One mesh (idx: its triangles, into points of `p`, four numbers each of which the first three are sixteenths of a metre) reduced in turn to each of `errors`, in metres and rising. */
export function simplify(idx: Uint16Array | Uint32Array, p: Int16Array, errors: readonly number[]): Uint32Array[] {
  // its own corners, numbered from nought
  const all = Uint32Array.from(idx).sort(); let n = 0; for (let i = 0; i < all.length; i++) if (!i || all[i] !== all[i - 1]) all[n++] = all[i];
  const at = new Map<number, number>(); for (let v = 0; v < n; v++) at.set(all[v], v); let T = Uint32Array.from(idx, (v) => at.get(v)!), len = T.length;
  const P = new Float64Array(n * 3); for (let v = 0; v < n; v++) for (let j = 0; j < 3; j++) P[v * 3 + j] = p[all[v] * 4 + j] / 16;
  // how far a point is from the planes that met at each corner: the sum of their squares, each plane counted alike whatever its face's area. So no corner goes
  // further than the error from any face it was of: by area, a slab's narrow end weighs next to nothing, and the whole slab folds up
  const Q = new Float64Array(n * 10);
  const plane = (v: number, a: number, b: number, c: number, d: number) => { const o = v * 10; Q[o] += a * a; Q[o + 1] += a * b; Q[o + 2] += a * c; Q[o + 3] += a * d; Q[o + 4] += b * b; Q[o + 5] += b * c; Q[o + 6] += b * d; Q[o + 7] += c * c; Q[o + 8] += c * d; Q[o + 9] += d * d; };
  const off = (v: number, to: number) => { const o = v * 10, x = P[to * 3], y = P[to * 3 + 1], z = P[to * 3 + 2]; return Q[o] * x * x + Q[o + 4] * y * y + Q[o + 7] * z * z + Q[o + 9] + 2 * (Q[o + 1] * x * y + Q[o + 2] * x * z + Q[o + 3] * x + Q[o + 5] * y * z + Q[o + 6] * y + Q[o + 8] * z); };
  const N = new Float64Array(3), normal = (a: number, b: number, c: number) => { const ux = P[b * 3] - P[a * 3], uy = P[b * 3 + 1] - P[a * 3 + 1], uz = P[b * 3 + 2] - P[a * 3 + 2], vx = P[c * 3] - P[a * 3], vy = P[c * 3 + 1] - P[a * 3 + 1], vz = P[c * 3 + 2] - P[a * 3 + 2]; N[0] = uy * vz - uz * vy; N[1] = uz * vx - ux * vz; N[2] = ux * vy - uy * vx; return Math.hypot(N[0], N[1], N[2]); };
  const edges = new Map<number, number>(); for (let t = 0; t < len; t += 3) for (let k = 0; k < 3; k++) { const a = T[t + k], b = T[t + ((k + 1) % 3)], e = a < b ? a * n + b : b * n + a; edges.set(e, (edges.get(e) ?? 0) + 1); }
  for (let t = 0; t < len; t += 3) {
    const a = T[t], l = normal(a, T[t + 1], T[t + 2]); if (!l) continue; const x = N[0] / l, y = N[1] / l, z = N[2] / l, d = -(x * P[a * 3] + y * P[a * 3 + 1] + z * P[a * 3 + 2]);
    for (let k = 0; k < 3; k++) {
      const u = T[t + k], v = T[t + ((k + 1) % 3)]; plane(u, x, y, z, d); if (edges.get(u < v ? u * n + v : v * n + u) !== 1) continue;
      // an open edge is held by a plane through it, square to its face
      const ex = P[v * 3] - P[u * 3], ey = P[v * 3 + 1] - P[u * 3 + 1], ez = P[v * 3 + 2] - P[u * 3 + 2], s = Math.hypot(ex, ey, ez); if (!s) continue; const qx = (ey * z - ez * y) / s, qy = (ez * x - ex * z) / s, qz = (ex * y - ey * x) / s, qd = -(qx * P[u * 3] + qy * P[u * 3 + 1] + qz * P[u * 3 + 2]); plane(u, qx, qy, qz, qd); plane(v, qx, qy, qz, qd);
    }
  }
  edges.clear();
  // each solid's longest side: one no more than twice the error allowed goes altogether, and a longer one never does, however thin: a lattice's bars are each finer than that, and together a spire
  const up = Uint32Array.from({ length: n }, (_, v) => v), find = (v: number) => { while (up[v] !== v) { up[v] = up[up[v]]; v = up[v]; } return v; }; for (let t = 0; t < len; t += 3) { const a = find(T[t]), b = find(T[t + 1]), c = find(T[t + 2]); up[a] = up[b] = up[c] = Math.min(a, b, c); }
  const lo = new Float64Array(n * 3).fill(Infinity), hi = new Float64Array(n * 3).fill(-Infinity), long = new Float64Array(n), root = new Uint32Array(n), there = new Uint8Array(n); for (let v = 0; v < n; v++) { const r = find(v); for (let j = 0; j < 3; j++) { lo[r * 3 + j] = Math.min(lo[r * 3 + j], P[v * 3 + j]); hi[r * 3 + j] = Math.max(hi[r * 3 + j], P[v * 3 + j]); } } for (let v = 0; v < n; v++) { const r = find(v); long[v] = Math.max(hi[r * 3] - lo[r * 3], hi[r * 3 + 1] - lo[r * 3 + 1], hi[r * 3 + 2] - lo[r * 3 + 2]); root[v] = r; }

  const to = new Uint32Array(n), busy = new Uint8Array(n), first = new Uint32Array(n + 1), f32 = new Float32Array(1), bits = new Uint32Array(f32.buffer), count = new Uint32Array(8193), out: Uint32Array[] = [];
  for (const error of errors) {
    const most = error * error; let w = 0; for (let t = 0; t < len; t += 3) if (long[T[t]] > 2 * error) { T[w] = T[t]; T[w + 1] = T[t + 1]; T[w + 2] = T[t + 2]; w += 3; } len = w; const before = T.slice(0, len);
    for (let pass = 0; pass < 40 && len; pass++) {
      // the triangles at each corner
      first.fill(0); for (let i = 0; i < len; i++) first[T[i] + 1]++; for (let v = 0; v < n; v++) first[v + 1] += first[v]; const fans = new Uint32Array(len), put = first.slice(); for (let i = 0; i < len; i++) fans[put[T[i]]++] = (i / 3) | 0;
      // every edge that may go, and which way, the cheapest first
      const A: number[] = [], B: number[] = [], K: number[] = []; count.fill(0);
      for (let t = 0; t < len; t += 3) for (let k = 0; k < 3; k++) {
        const a = T[t + k], b = T[t + ((k + 1) % 3)]; if (a > b) { let twin = false; for (let f = first[a]; f < first[a + 1] && !twin; f++) { const o = fans[f] * 3; for (let j = 0; j < 3; j++) if (T[o + j] === b && T[o + ((j + 1) % 3)] === a) twin = true; } if (twin) continue; }
        const ab = off(a, b) + off(b, b), ba = off(a, a) + off(b, a), c = Math.max(0, Math.min(ab, ba)); if (c > most) continue;
        f32[0] = c; const key = bits[0] >>> 18; A.push(ab <= ba ? a : b); B.push(ab <= ba ? b : a); K.push(key); count[key + 1]++;
      }
      if (!A.length) break; for (let k = 0; k < 8192; k++) count[k + 1] += count[k]; const order = new Uint32Array(A.length); for (let e = 0; e < A.length; e++) order[count[K[e]]++] = e;
      for (let v = 0; v < n; v++) to[v] = v; busy.fill(0); let gone = 0;
      for (const e of order) {
        const a = A[e], b = B[e]; if (busy[a] || busy[b]) continue;
        // no face may turn over, nor far from where it faced
        let bad = false; for (let f = first[a]; f < first[a + 1] && !bad; f++) { const o = fans[f] * 3, u = to[T[o]], v = to[T[o + 1]], x = to[T[o + 2]]; if (u === b || v === b || x === b || u === v || v === x || u === x) continue; const l = normal(u, v, x), nx = N[0], ny = N[1], nz = N[2], m = normal(u === a ? b : u, v === a ? b : v, x === a ? b : x); if (nx * N[0] + ny * N[1] + nz * N[2] <= 0.25 * l * m) bad = true; }
        if (bad) continue; to[a] = b; busy[a] = busy[b] = 1; gone++; for (let j = 0; j < 10; j++) Q[b * 10 + j] += Q[a * 10 + j];
      }
      if (!gone) break; w = 0; for (let t = 0; t < len; t += 3) { const a = to[T[t]], b = to[T[t + 1]], c = to[T[t + 2]]; if (a === b || b === c || a === c) continue; T[w] = a; T[w + 1] = b; T[w + 2] = c; w += 3; }
      const was = len; len = w; if (len > was * GAIN) break;
    }
    there.fill(0); for (let t = 0; t < len; t += 3) there[root[T[t]]] = 1; for (let t = 0; t < before.length; t += 3) if (!there[root[before[t]]]) { T[len++] = before[t]; T[len++] = before[t + 1]; T[len++] = before[t + 2]; }
    out.push(Uint32Array.from(T.subarray(0, len), (v) => all[v]));
  }
  return out;
}
