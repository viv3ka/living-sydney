/** The walkers of engine/people.ts nearest the eye, drawn as the people of this folder: ?perf=folk.
 *
 *  Where everybody is stays the walking model's to say. engine/people.ts hands over the pieces of street round the eye; here each
 *  frame the same lattice is gone through that the marks' shader goes through (people-plan.ts placeAt), so that a mark gives way
 *  to a person in its own place. Who they are is dealt once, by the street and the hour (mix.ts), and kept until they leave it. */
import type * as THREE from 'three';
import { hk, type Stream } from '../people-plan.ts';
import { CAST, SLEEVE, person } from './people.ts';
import { simplify, type Level } from './simplify.ts';
import { FOLK_F, FOLK_V, POSE, bodyOf } from './folk-gl.ts';
import { centreAt, party, ready, type City, type Person, type Ready, type Scene } from './mix.ts';
import { K, Poses, type PoseKit } from './poses.ts';

export type FolkKit = PoseKit & Pick<typeof import('three'), 'ShaderMaterial' | 'Vector3' | 'Group'>;
export interface FolkDeps { T: FolkKit; U: Record<string, { value: unknown }>; vert: string; frag: string; city: City; dark: boolean; renderer: THREE.WebGLRenderer }
/** triangles at each level after the whole figure, and the pixels a level may stray before it gives way: as the prototype's page */
const TRIS = [1200, 680, 380, 210, 110, 60], PX = 0.55, MOST = 4096, LEVELS = TRIS.length + 1;
/** A run of lattice places of one stream on one stretch of a link, in the map's frame */
export interface Run { st: Stream; /** the plan's own numbers for the stream: data and densities, eight each */ data: Float32Array; dyn: Float32Array; b0: number; b1: number; n: number; /** four vertices: east, height, south, metres along */ v: Float32Array; /** a ball round it, people and all */ ball?: [number, number, number, number]; /** how the street is (street()) */ at: Street }
export interface Street { scene: Scene; steps: boolean; noChild: boolean }
interface Part { m: THREE.Mesh; g: THREE.InstancedBufferGeometry; uFirst: { value: number } }
interface Known { list: Person[]; seen: number }

/** What kind of place a stream's link is, for the deal: the survey's four, blended. From what the map says of the link (a path, a
 *  mall, steps, its slope, a station at its end) and the class of rhythm the walking model gave it. */
export function street(st: Stream, kind: string, grade: number, city: City): Street {
  const km = Math.hypot(st.mx, st.mz) / 1000, centre = centreAt(city, km), r = st.rhythm, noon = r.weekday[12], eight = r.weekday[8], green = r.weather === 'recreation' || kind === 'track' || kind === 'path' || kind === 'shared';
  const shops = kind === 'mall' ? 1 : noon > 0.085 ? 0.7 : 0.3, place: Scene['place'] = green ? { park: 0.8, homes: 0.2 } : kind === 'mall' ? { shops: 1 - 0.5 * centre, centre: 0.5 * centre }
    : { centre: centre * (r.weather === 'commute' ? 0.9 : 0.65), shops: (1 - centre * 0.65) * (eight > 0.15 ? 0.1 : shops), homes: (1 - centre * 0.65) * (eight > 0.15 ? 0.9 : 1 - shops) };
  const steps = kind === 'steps'; return { scene: { city, centre, place, weekend: false, hour: 12, access: steps ? 0 : Math.max(0, Math.min(1, 0.9 - Math.abs(grade) / 10 + (st.station ? 0.15 : 0))) }, steps, noChild: !!r.children || st.school > 0 };
}

function ball(v: Float32Array): [number, number, number, number] {
  const lo = [1e9, 1e9, 1e9], hi = [-1e9, -1e9, -1e9]; for (let i = 0; i < 16; i += 4) for (let k = 0; k < 3; k++) { lo[k] = Math.min(lo[k], v[i + k]); hi[k] = Math.max(hi[k], v[i + k]); }
  return [(lo[0] + hi[0]) / 2, (lo[1] + hi[1]) / 2 + 1, (lo[2] + hi[2]) / 2, Math.hypot(hi[0] - lo[0], hi[1] - lo[1], hi[2] - lo[2]) / 2 + 12];
}
export class Folk {
  readonly group: THREE.Group; on = false; drawn = 0; runs: Run[] = []; hour = 12; weekend = false;
  private readonly cast: { levels: Level[]; bands: [number, number][]; body: number }[] = []; private parts: (Part | undefined)[][] = []; readonly poses: Poses; private readonly known = new Map<number, Known>(); private readonly made = new Map<Street, { hour: number; ready: Ready }>();
  private readonly shared: Record<string, { value: unknown }>; private tick = 0; private readonly planes = new Float64Array(24);
  constructor(private readonly D: FolkDeps) {
    this.group = new D.T.Group(); this.group.matrixAutoUpdate = false; const gl = D.renderer.getContext(); this.poses = new Poses(D.T, MOST, CAST.length * LEVELS, !!gl.getExtension('EXT_color_buffer_float'));
    this.shared = { ...D.U, ...this.poses.uniforms, uT: { value: 0 }, uPpm: { value: 1 }, uEye: { value: new D.T.Vector3() }, uWire: { value: 0 }, uMute: { value: 0 } };
  }
  /** Model one more of the cast, a few hundredths of a second's work; true once all are there. */
  grow(): boolean {
    const i = this.cast.length; if (i >= CAST.length) return (this.on = true);
    const levels = simplify(person(CAST[i], i + 1), TRIS), bands: [number, number][] = []; let top = Infinity; for (let l = 0; l < levels.length - 1; l++) { const e = Math.max(levels[l + 1].err, 1e-4), hi = Math.min(top, (PX / e) * 1.5), lo = Math.min(hi / 1.45, (PX / e) * 1.05); bands.push([hi, lo]); top = lo; } bands.push([0, 0]);
    this.cast.push({ levels, bands, body: bodyOf(CAST[i]) }); this.parts.push([]); return false;
  }
  private part(c: number, l: number): Part {
    const have = this.parts[c][l]; if (have) return have; const { T } = this.D, L = this.cast[c].levels[l], k = CAST[c], B = this.cast[c].bands[l], g = new T.InstancedBufferGeometry(), hat = { straw: 2, scarf: 3, cap: 0, bucket: 4, beanie: 5 }[k.hat ?? 'cap'];
    g.setAttribute('position', new T.BufferAttribute(L.b, 3)); g.setAttribute('a', new T.BufferAttribute(L.a, 4)); g.setAttribute('b', new T.BufferAttribute(L.b, 3)); g.setAttribute('shade', new T.BufferAttribute(L.shade, 2)); g.setIndex(new T.BufferAttribute(L.index, 1));
    const uFirst = { value: 0 }, m = new T.Mesh(g, new T.ShaderMaterial({ uniforms: { ...this.shared, uFirst, uBand: { value: new T.Vector3(B[0], B[1], l === this.cast[c].levels.length - 1 ? 1 : 0) }, uKid: { value: k.child ? 1 : 0 }, uBag: { value: k.bag === 'pack' ? 2 : k.bag ? 1 : 0 }, uMore: { value: new T.Vector3(k.socks ? 1 : 0, k.shoes === 'chunky' ? 0.034 : 0.019, SLEEVE[k.top]) }, uRun: { value: k.runner ? 1 : 0 }, uAged: { value: k.stick ? 2 : k.old ? 1 : 0 }, uPaint: { value: new T.Vector4(k.glasses ?? 0, k.paintTop ?? 0, k.paintLeg ?? 0, k.hat ? hat : k.dress ? 1 : 0) } }, vertexShader: this.D.vert + FOLK_V, fragmentShader: this.D.frag + FOLK_F, defines: this.D.dark ? { DARK: 1 } : {}, side: K.DoubleSide }));
    m.frustumCulled = false; m.renderOrder = 8; m.matrixAutoUpdate = false; const p: Part = { m, g, uFirst }; this.group.add(m); return (this.parts[c][l] = p);
  }
  /** Who stands at place `km` of a stream, dealt the first time they are seen. */
  private at(run: Run, km: number, seed: number, variant: boolean, speed: number, kind: number): Person[] {
    const key = seed * 65536 + km, k = this.known.get(key); if (k) { k.seen = this.tick; return k.list; }
    const S = run.at; let m = this.made.get(S); if (!m || Math.abs(m.hour - this.hour) > 0.1 || m.ready.s.weekend !== this.weekend) this.made.set(S, (m = { hour: this.hour, ready: ready({ ...S.scene, hour: this.hour, weekend: this.weekend }) }));
    const list = party(m.ready, (i) => hk(km, seed, 64 + i), { running: kind === 1, child: kind === 0 && variant, noChild: S.noChild, quick: speed > 1.3, steps: S.steps }); this.known.set(key, { list, seen: this.tick }); return list;
  }
  hide() { this.group.visible = false; this.drawn = 0; }
  /** Everybody near for this frame: `near` is engine/people.ts's radius and the width of its hand-over, about `from`. */
  frame(cam: THREE.PerspectiveCamera, uPT: number, since: number, near: THREE.Vector2, from: THREE.Vector3) {
    this.group.visible = true; this.tick++; const e = cam.position, ppm0 = 1 / (this.D.U.uPx.value as number), P = this.planes, A = cam.projectionMatrix.elements, B = cam.matrixWorldInverse.elements;
    for (let c = 0; c < 4; c++) { const at = (r: number) => A[r] * B[c * 4] + A[r + 4] * B[c * 4 + 1] + A[r + 8] * B[c * 4 + 2] + A[r + 12] * B[c * 4 + 3], w = at(3); for (let k = 0; k < 3; k++) { const v = at(k); P[k * 8 + c] = w + v; P[k * 8 + 4 + c] = w - v; } }
    for (let i = 0; i < 24; i += 4) { const l = 1 / Math.hypot(P[i], P[i + 1], P[i + 2]); P[i] *= l; P[i + 1] *= l; P[i + 2] *= l; P[i + 3] *= l; }
    this.poses.clear();
    for (const run of this.runs) {
      const V = run.v, o = (run.ball ??= ball(V)); let here = true; for (let i = 0; i < 24; i += 4) if (P[i] * o[0] + P[i + 1] * o[1] + P[i + 2] * o[2] + P[i + 3] < -o[3]) { here = false; break; } if (!here) continue;
      const d = run.data, y = run.dyn, sp = Math.abs(d[0]), gap = d[1], N = Math.floor((sp * 3600) / gap + 0.5), J = d[5], sh = (N * uPT) / 3600, L = d[4], S = Math.floor(d[3] * 16777216), kind = Math.floor(y[2] + 0.001), v = run.v, first = Math.ceil(run.b0 / gap - sh - J * 0.5), g = Math.sign(d[0]);
      for (let j = 0; j < run.n; j++) {
        const k = first + j, km = ((k % N) + N) % N, x = (k + sh + J * (hk(km, S, 0) - 0.5)) * gap; if (x < run.b0 || x >= run.b1) continue;
        const te = since - x / sp; let den = y[0] + y[1] * te; if (te >= y[4] && te < y[4] + y[6]) den += y[5]; if (hk(km, S, 1) >= den) continue;
        const a = g > 0 ? x : L - x; let q = 0; if (a > v[7] && v[11] > v[7]) q = 4; if (a > v[11] && v[15] > v[11]) q = 8;
        const f = Math.min(1, Math.max(0, (a - v[q + 3]) / Math.max(v[q + 7] - v[q + 3], 0.01))), ex = v[q + 4] - v[q], ez = v[q + 6] - v[q + 2], l = Math.max(Math.hypot(ex, ez), 1e-4), dx = (ex / l) * g, dz = (ez / l) * g, lat = d[2] + (hk(km, S, 2) - 0.5) * d[6];
        const px = v[q] + ex * f + dz * lat, py = v[q + 1] + (v[q + 5] - v[q + 1]) * f, pz = v[q + 2] + ez * f - dx * lat;
        if (Math.hypot(px - from.x, py - from.y, pz - from.z) >= near.x - near.y * hk(km, S, 5)) continue; // the marks draw this one
        const list = this.at(run, km, S, hk(km, S, 3) < y[2] - kind, sp, kind); let seen = true; for (let i = 0; i < 24; i += 4) if (P[i] * px + P[i + 1] * (py + 0.9) + P[i + 2] * pz + P[i + 3] < -2) { seen = false; break; } if (!seen) continue;
        const ppm = ppm0 / Math.max(Math.hypot(px - e.x, py + 1 - e.y, pz - e.z), 0.1), fade = Math.min(1, Math.max(0, Math.min(a, L - a) / Math.max(Math.min(1.5, L * 0.25), 0.01))), way = Math.atan2(dz, dx);
        list.forEach((who, i) => {
          const c = this.cast[who.c], K_ = CAST[who.c], out = i ? 0.5 + 0.45 * (i - 1) : 0, back = i > 1 ? 0.25 : 0; let lv = 0; while (lv < c.levels.length - 1 && ppm <= c.bands[lv][1]) lv++;
          const pose = K_.runner ? POSE.run : K_.aid === 'chair' || K_.aid === 'power' ? POSE.sit : K_.aid ? POSE.push : who.hand && list.length > 1 ? POSE.hand : POSE.walk;
          // how far they have walked, measured back from now, so that their feet keep to the street
          this.poses.add(who.c * LEVELS + lv, px + dz * out - dx * back, pz - dx * out - dz * back, way, py, who.who, pose, who.face, fade, y[3], x - sp * uPT + i * 0.4, sp, c.body);
        });
      }
    }
    if (this.tick % 120 === 0) { for (const [k, v] of this.known) if (this.tick - v.seen > 600) this.known.delete(k); if (this.made.size > 2000) this.made.clear(); }
    this.drawn = this.poses.n; this.shared.uT.value = uPT; this.shared.uPpm.value = ppm0; (this.shared.uEye.value as THREE.Vector3).copy(e);
    this.poses.sort(); for (let m = 0; m < this.poses.count.length; m++) { const n = this.poses.count[m], c = Math.floor(m / LEVELS), have = this.parts[c][m % LEVELS]; if (!n) { if (have) have.m.visible = false; continue; } const p = have ?? this.part(c, m % LEVELS); p.m.visible = true; p.g.instanceCount = n; p.uFirst.value = this.poses.first[m]; }
    if (this.drawn) this.poses.render(this.D.renderer, uPT);
  }
}
