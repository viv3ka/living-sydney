/**
 * The city in another year, and a landmark's own history. tools/years/ makes what this reads, beside the baked tiles: for each
 * building tile, the year of every building in it (bake_years.py), and for a landmark with stages, all of them in one mesh (bake_sites.py).
 * The shaders do the rest (era.ts). Loaded when a slider is first opened.
 */
import * as THREE from 'three';
import { treeMaterials } from './trees.ts';
import { ERA_BASE, ERA_OFF, ERA_SPANS, ERA_U, setEra } from './era.ts';
import type { Ahead, Gone } from './ahead.ts';
import type { Engine } from './engine.ts';
import { splitClear } from './glass.ts';

export interface Site { name: string; /** the landmarks it is made of, where it is more than one: a college's buildings */ names?: string[]; /** what to say of the years before its first stage */ before?: string; /** has a lighter form too, for when it is far off */ mid?: 1; from: number; to: number; /** where to see it from */ view: { lat: number; lon: number; dist: number; az: number; tilt: number }; stages: [number, string, string][]; x: number; z: number; r: number; /** ground left open there in earlier years (era.ts, inPit) */ pit?: { at: [number, number, number, number]; boxes: [number, number, number, number][]; from: number; to: number } }
/** What is known of a building's year: 0 nothing, 1 an estimate, 2 a date. */
export type Known = { year: number; kind: number };
interface Index { from: number; /** whether the trees have years too (bake_trees.py) */ trees?: boolean; /** when the first tower over the old height limit was finished */ tall: number; v: string; sites: Site[]; spans: { name: string; year: number; box: [number, number, number, number] }[] }
interface Marks { rows: Uint8Array; kinds: Uint8Array; /** the year a plan takes each away, where one does */ gone: Map<number, number> }
const SC = 32767 / 16, /** metres past its edge within which a landmark is drawn whole */ NEAR = 1200;

async function read(url: string): Promise<ArrayBuffer> { const r = await fetch(url); if (!r.ok) throw new Error(`${url}: ${r.status}`); return r.arrayBuffer(); }

export class Years {
  /** the year the whole city is shown in, null for today */ year: number | null = null;
  /** the landmark with its own slider out, and its year */ site: number | null = null; siteYear = 0;
  private on = false; private ways = new WeakMap<THREE.BufferGeometry, 1>(); private marks = new Map<string, Marks>(); private flying = 0; private made: (THREE.Mesh[] | null)[] = []; /** the whole form of a site with a lighter one: asked for when the camera is near */ private whole: (THREE.Mesh[] | null)[] = []; private seen = '';
  private constructor(private en: Engine, readonly index: Index, /** what is planned, where that is known */ readonly ahead: Ahead | null) { if (ahead) en.city.plans = ahead.meshes; index.spans.slice(0, ERA_SPANS).forEach((s, i) => { ERA_U.uSpanBox.value[i].set(...s.box); ERA_U.uSpanYear.value[i] = s.year - ERA_BASE; }); index.sites.forEach((s, k) => { if (!s.pit) return; ERA_U.uPitAt.value.set(...s.pit.at); ERA_U.uPitBox.value.forEach((v, i) => v.set(...(s.pit!.boxes[i] ?? [1, -1, 1, -1]))); ERA_U.uPitYear.value.set(s.pit.from - ERA_BASE, s.pit.to - ERA_BASE, k); }); en.city.isUp = (key, row) => this.standing(key, row); en.city.staged = (b) => index.sites.some((s, k) => ERA_U.uSiteYear.value[k] >= 0 && s.x > b[0] && s.x < b[2] && s.z > b[1] && s.z < b[3] && b[2] - b[0] > s.r); en.onFrame.push(() => this.frame()); }
  static async open(en: Engine): Promise<Years> { const r = await fetch('city/y/index.json', { cache: 'no-cache' }); if (!r.ok) throw new Error('no years for this city'); const d = await r.json(), a = await import('./ahead.ts').then((m) => m.Ahead.open(en)).catch((e) => { console.warn('plans:', e); return null; }); if (d.trees) await Years.ready(en); return new Years(en, d, a); }
  private static kept: THREE.Material[] = [];
  /** Has the card build the trees' shaders with the years in them while the page goes on, for the slider's first frame not to wait on them; three seconds at most. */
  private static async ready(en: Engine) {
    const s = new THREE.Scene(), g = new THREE.BufferGeometry(); for (const n of ['position', 'part', 'inst', 'kind', 'grow']) g.setAttribute(n, new THREE.Float32BufferAttribute(new Float32Array(12), 4));
    for (const m of [...en.city.near.warmers(), ...treeMaterials.filter((m) => !m.defines?.ARBOR).map((m) => new THREE.Mesh(g, m))]) { const o = m.material as THREE.ShaderMaterial, c = new THREE.ShaderMaterial({ uniforms: o.uniforms, vertexShader: o.vertexShader, fragmentShader: o.fragmentShader, defines: { ...o.defines }, alphaToCoverage: o.alphaToCoverage }); setEra([c], true); this.kept.push(c); s.add(new THREE.Mesh(m.geometry, c)); }
    await Promise.race([en.r.compileAsync(s, en.rig.cam).catch(() => {}), new Promise((r) => setTimeout(r, 3000))]);
  }
  private get shown(): number | null { return this.site !== null ? this.siteYear : this.year; }
  /** Whether an earlier year is shown, of the city or of a landmark. */
  get past(): boolean { const y = this.shown; return y !== null && y < new Date().getFullYear(); }
  /** What moves belongs to today, and is put away while any other year is shown. */
  get away(): boolean { const y = this.shown; return y !== null && y !== new Date().getFullYear(); }
  /** Whether a bridge with a date is up in the year shown. */
  bridgeUp(name: string): boolean { const s = this.index.spans.find((q) => q.name === name); return !s || this.year === null || this.year >= s.year; }
  siteNamed(name: string): number { return this.index.sites.findIndex((s) => s.name === name || s.names?.includes(name)); }
  setYear(y: number | null) { this.year = y; if (y !== null) this.site = null; this.apply(); }
  setSite(k: number | null, y = 0) { this.site = k; this.siteYear = y; if (k !== null) this.year = null; this.apply(); }
  private apply() {
    const on = this.year !== null || this.site !== null, S = ERA_U.uSiteYear.value, last = new Date().getFullYear() + 1;
    ERA_U.uYear.value = this.year === null ? ERA_OFF : this.year - ERA_BASE; const today = new Date().getFullYear();
    // today's buildings keep their own colours in the years ahead, for the plans to stand out from
    ERA_U.uPale.value = this.year === null ? 0 : Math.min(1, Math.max(0, 1 - (this.year - today))); this.ahead?.show(this.year !== null && this.year > today);
    // a landmark is drawn by its stages once they have come, and until then as the tiles have it
    S.fill(-1); this.index.sites.forEach((_, k) => { const y = this.site === k ? this.siteYear : this.year; if (on && y !== null) { if (!this.made[k]) void this.make(k, false); else if (y < last && (this.laid[k] ||= this.ready(k))) S[k] = y - ERA_BASE; } this.show(k); });
    if (!on) this.laid = []; if (on !== this.on) { this.on = on; setEra([...this.en.city.buildingMaterials(), ...(this.index.trees ? treeMaterials : [])], on); }
    const now = `${ERA_U.uYear.value.toFixed(2)},${[...S].map((v) => v.toFixed(2))}`; if (now !== this.seen) { this.seen = now; this.en.sDirty = true; }
  }
  /** Draws a landmark's stages in the form that suits how far off it is. */
  private show(k: number) {
    const s = this.index.sites[k], up = ERA_U.uSiteYear.value[k] >= 0, c = this.en.rig.cam.position, near = !!s.mid && Math.hypot(c.x - s.x, c.y, c.z - s.z) < s.r + NEAR;
    if (up && near && !this.whole[k]) void this.make(k, true); const full = near && !!this.whole[k];
    for (const o of this.whole[k] ?? []) o.visible = up && full; for (const o of this.made[k] ?? []) o.visible = up && !full; if (up && this.was[k] !== full) { this.was[k] = full; this.en.sDirty = true; }
  }
  private was: boolean[] = [];
  /** the landmarks whose tiles have their years, without which the tiles would draw today's over the stages */ private laid: boolean[] = [];
  /** the tiles whose years have been asked for and answered, for good or ill */ private told = new WeakSet<THREE.BufferGeometry>();
  private ready(k: number): boolean {
    const s = this.index.sites[k]; let any = false;
    for (const t of this.en.city.buildingTiles()) { const o = t.objs[0] as THREE.Mesh, h = (t.kind === 'l' ? 2000 : 500) + s.r; if (Math.abs(o.position.x - s.x) > h || Math.abs(o.position.z - s.z) > h) continue; if (!this.told.has(o.geometry)) return false; any = true; }
    return any;
  }
  private making = new Set<string>();
  private async make(k: number, whole: boolean) {
    const key = `${k}${whole}`; if (this.making.has(key)) return; this.making.add(key);
    try {
      const b = await read(`city/y/site_${k}${this.index.sites[k].mid && !whole ? '_m' : ''}.bin?v=${this.index.v}`), d = new DataView(b); if (d.getUint32(0) !== 0x4c425331) throw new Error('unknown stages format'); // "LBS1"
      const n = d.getUint32(4, true), m = d.getUint32(8, true), g = new THREE.BufferGeometry(), s = this.index.sites[k]; let o = 12;
      g.setAttribute('pos4', new THREE.BufferAttribute(new Int16Array(b, o, n * 4), 4, true)); o += n * 8; g.setAttribute('attr', new THREE.BufferAttribute(new Uint8Array(b, o, n * 4), 4, true)); o += n * 4;
      g.setAttribute('era', new THREE.BufferAttribute(new Uint8Array(b, o, n * 4), 4, true)); o += n * 4; const idx = new Uint32Array(b, o, m), split = splitClear(g.getAttribute('attr').array as Uint8Array, idx); g.setIndex(new THREE.BufferAttribute(split ? split[0] : idx, 1)); g.boundingSphere = new THREE.Sphere(new THREE.Vector3(0, 30 / SC, 0), (s.r + 80) / SC);
      const mats = this.en.city.buildingMaterials(), put = (q: THREE.BufferGeometry, m: THREE.Material, order: number) => { const o = new THREE.Mesh(q, m); o.position.set(s.x, 0, s.z); o.scale.setScalar(SC); o.renderOrder = order; o.matrixAutoUpdate = false; o.updateMatrix(); o.visible = false; this.en.scene.add(o); return o; }, o3 = put(g, mats[0], 7), all = [o3];
      // glass that is seen through goes over what stands behind it, as in the tiles (tiles.ts), and casts no shadow
      if (split) { const q = new THREE.BufferGeometry(); for (const a of ['pos4', 'attr', 'era']) q.setAttribute(a, g.getAttribute(a)); q.setIndex(new THREE.BufferAttribute(split[1], 1)); q.boundingSphere = g.boundingSphere; const c = put(q, mats[2], 13); c.userData.clear = true; all.push(c); }
      o3.userData.sink = this.en.city.sinkD; o3.userData.land = true;     // its own shader sinks it when another building is looked at by itself (focus.ts)
      this.en.casters.push(o3); if (whole) this.whole[k] = all; else this.made[k] = all; this.apply();
    } catch (e) { console.warn('stages:', e); setTimeout(() => { this.making.delete(key); if (this.on) this.apply(); }, 8000); }
  }
  /** Gives the building tiles in view their years, the nearest first, a few files at a time. */
  private frame() {
    if (!this.on) return; this.index.sites.forEach((s, k) => { if (s.mid) this.show(k); }); this.plant();
    if (this.flying >= 8) return; const c = this.en.rig.cam.position, far = (o: THREE.Object3D) => Math.hypot(o.position.x - c.x, o.position.z - c.z);
    const due = [...this.en.city.buildingTiles()].filter((t) => !this.ways.has((t.objs[0] as THREE.Mesh).geometry)).sort((a, b) => far(a.objs[0]) - far(b.objs[0]));
    for (const t of due) {
      if (this.flying >= 8) return; const g = (t.objs[0] as THREE.Mesh).geometry; this.ways.set(g, 1); this.flying++;
      read(`city/y/${t.kind}/${t.tx}_${t.ty}.bin?v=${this.index.v}`).then((b) => {
        const d = new DataView(b); if (d.getUint32(0) !== 0x4c425931) throw new Error('unknown years format'); // "LBY1"
        const n = d.getUint32(4, true), m = d.getUint32(8, true), runs = new Uint32Array(b, 12, n), y = new Uint8Array(b, 12 + 4 * n, n), kind = new Uint8Array(b, 12 + 5 * n, n), total = g.getAttribute('pos4').count, a = new Uint8Array(total * 4), gone = this.goneFrom(t.key, n); let o = 0;
        for (let i = 0; i < n; i++) for (let e = o + runs[i]; o < e; o++) { a[o * 4] = y[i]; a[o * 4 + 1] = kind[i]; a[o * 4 + 2] = gone.run.get(i) ?? 0; }
        if (o !== total) throw new Error('years made from another bake of this tile'); const at = new THREE.BufferAttribute(a, 4, true); for (const x of t.objs) (x as THREE.Mesh).geometry.setAttribute('era', at);
        if (m) this.marks.set(t.key, { rows: new Uint8Array(b, 12 + 6 * n, m), kinds: new Uint8Array(b, 12 + 6 * n + m, m), gone: gone.row }); this.en.sDirty = true;
      }).catch((e) => console.warn('years:', t.key, e)).finally(() => { this.flying--; this.told.add(g); this.apply(); });
    }
  }
  private asked = new WeakSet<object>();
  /** The same for the tree tiles: when each tree was planted and how fast its kind grows. */
  private plant() {
    if (this.index.trees && this.year !== null) for (const t of this.en.city.treeTiles()) {
      if (this.flying >= 8) return; if (this.asked.has(t)) continue; this.asked.add(t); this.flying++;
      read(`city/y/t/${t.tx}_${t.ty}.bin?v=${this.index.v}`).then((b) => {
        const d = new DataView(b); if (d.getUint32(0) !== 0x4c425431) throw new Error('unknown trees format'); // "LBT1"
        const n = d.getUint32(4, true), part = (k: number) => new Uint8Array(b, 8 + k * n, n); this.en.city.plant(t, part(0), part(1), part(2)); this.en.sDirty = true;
      }).catch((e) => console.warn('years of trees:', t.key, e)).finally(() => { this.flying--; });
    }
  }
  /** What is known of the year of a building picked from the map (tiles.ts pick); null before its tile's years are in. */
  known(id: string): Known | null { const [key, row] = id.split(':'), m = this.marks.get(key); return m && m.kinds[+row] < 3 ? { year: m.rows[+row] ? m.rows[+row] + ERA_BASE : 0, kind: m.kinds[+row] } : null; }
  /** The buildings of a tile that plans take away: their years, as bytes for the shader and whole. */
  private goneFrom(key: string, n: number) {
    const G: Gone | undefined = this.ahead?.file.gone[key], run = new Map<number, number>(), row = new Map<number, number>(); if (!G) return { run, row }; if (G.n !== n) { console.warn('plans made from another bake of', key); return { run, row }; }
    for (let i = 0; i < G.run.length; i += 2) run.set(G.run[i], Math.min(255, G.run[i + 1] - ERA_BASE)); for (let i = 0; i < G.row.length; i += 2) row.set(G.row[i], G.row[i + 1]); return { run, row };
  }
  /** Whether a building is up in the year shown, for a click to find it. */
  private standing(key: string, row: number): boolean { if (this.year === null) return true; const m = this.marks.get(key); if (m && this.year >= (m.gone.get(row) ?? 9999)) return false; return !m || m.kinds[row] === 0 || m.kinds[row] === 3 || m.rows[row] + ERA_BASE <= this.year; }
}
