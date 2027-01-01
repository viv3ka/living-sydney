/**
 * The city in another year, and a landmark's own history. tools/years/ makes what this reads, beside the baked tiles: for each
 * building tile, the year of every building in it (bake_years.py), and for a landmark with stages, all of them in one mesh (bake_sites.py).
 * The shaders do the rest (era.ts). Loaded when a slider is first opened.
 */
import * as THREE from 'three';
import { ERA_BASE, ERA_OFF, ERA_SPANS, ERA_U, setEra } from './era.ts';
import type { Engine } from './engine.ts';

export interface Site { name: string; from: number; to: number; /** where to see it from */ view: { lat: number; lon: number; dist: number; az: number; tilt: number }; stages: [number, string, string][]; x: number; z: number; r: number }
/** What is known of a building's year: 0 nothing, 1 an estimate, 2 a date. */
export type Known = { year: number; kind: number };
interface Index { from: number; /** when the first tower over the old height limit was finished */ tall: number; v: string; sites: Site[]; spans: { name: string; year: number; box: [number, number, number, number] }[] }
interface Marks { rows: Uint8Array; kinds: Uint8Array }
const SC = 32767 / 16;

async function read(url: string): Promise<ArrayBuffer> { const r = await fetch(url); if (!r.ok) throw new Error(`${url}: ${r.status}`); return r.arrayBuffer(); }

export class Years {
  /** the year the whole city is shown in, null for today */ year: number | null = null;
  /** the landmark with its own slider out, and its year */ site: number | null = null; siteYear = 0;
  private on = false; private ways = new WeakMap<THREE.BufferGeometry, 1>(); private marks = new Map<string, Marks>(); private flying = 0; private made: (THREE.Mesh | null)[] = []; private seen = '';
  private constructor(private en: Engine, readonly index: Index) { index.spans.slice(0, ERA_SPANS).forEach((s, i) => { ERA_U.uSpanBox.value[i].set(...s.box); ERA_U.uSpanYear.value[i] = s.year - ERA_BASE; }); en.city.isUp = (key, row) => this.standing(key, row); en.city.staged = (b) => index.sites.some((s, k) => ERA_U.uSiteYear.value[k] >= 0 && s.x > b[0] && s.x < b[2] && s.z > b[1] && s.z < b[3] && b[2] - b[0] > s.r); en.onFrame.push(() => this.frame()); }
  static async open(en: Engine): Promise<Years> { const r = await fetch('city/y/index.json', { cache: 'no-cache' }); if (!r.ok) throw new Error('no years for this city'); return new Years(en, await r.json()); }
  /** What moves belongs to today, and is put away while the city or a landmark is shown in an earlier year. */
  get past(): boolean { const y = this.site !== null ? this.siteYear : this.year; return y !== null && y < new Date().getFullYear(); }
  /** Whether a bridge with a date is up in the year shown. */
  bridgeUp(name: string): boolean { const s = this.index.spans.find((q) => q.name === name); return !s || this.year === null || this.year >= s.year; }
  siteNamed(name: string): number { return this.index.sites.findIndex((s) => s.name === name); }
  setYear(y: number | null) { this.year = y; if (y !== null) this.site = null; this.apply(); }
  setSite(k: number | null, y = 0) { this.site = k; this.siteYear = y; if (k !== null) this.year = null; this.apply(); }
  private apply() {
    const on = this.year !== null || this.site !== null, S = ERA_U.uSiteYear.value, last = new Date().getFullYear() + 1;
    ERA_U.uYear.value = this.year === null ? ERA_OFF : this.year - ERA_BASE; ERA_U.uPale.value = this.year === null ? 0 : 1;
    // a landmark is drawn by its stages once they have come, and until then as the tiles have it
    S.fill(-1); this.index.sites.forEach((_, k) => { const y = this.site === k ? this.siteYear : this.year; if (on && y !== null) { if (!this.made[k]) void this.make(k); else if (y < last) S[k] = y - ERA_BASE; } if (this.made[k]) this.made[k]!.visible = S[k] >= 0; });
    if (on !== this.on) { this.on = on; setEra(this.en.city.buildingMaterials(), on); }
    const now = `${ERA_U.uYear.value.toFixed(2)},${[...S].map((v) => v.toFixed(2))}`; if (now !== this.seen) { this.seen = now; this.en.sDirty = true; }
  }
  private making = new Set<number>();
  private async make(k: number) {
    if (this.making.has(k)) return; this.making.add(k);
    try {
      const b = await read(`city/y/site_${k}.bin?v=${this.index.v}`), d = new DataView(b); if (d.getUint32(0) !== 0x4c425331) throw new Error('unknown stages format'); // "LBS1"
      const n = d.getUint32(4, true), m = d.getUint32(8, true), g = new THREE.BufferGeometry(), s = this.index.sites[k]; let o = 12;
      g.setAttribute('pos4', new THREE.BufferAttribute(new Int16Array(b, o, n * 4), 4, true)); o += n * 8; g.setAttribute('attr', new THREE.BufferAttribute(new Uint8Array(b, o, n * 4), 4, true)); o += n * 4;
      g.setAttribute('era', new THREE.BufferAttribute(new Uint8Array(b, o, n * 4), 4, true)); o += n * 4; g.setIndex(new THREE.BufferAttribute(new Uint32Array(b, o, m), 1)); g.boundingSphere = new THREE.Sphere(new THREE.Vector3(0, 30 / SC, 0), (s.r + 80) / SC);
      const o3 = new THREE.Mesh(g, this.en.city.buildingMaterials()[0]); o3.position.set(s.x, 0, s.z); o3.scale.setScalar(SC); o3.renderOrder = 7; o3.matrixAutoUpdate = false; o3.updateMatrix(); o3.visible = false;
      o3.userData.sink = this.en.city.sinkD; o3.userData.land = true;     // its own shader sinks it when another building is looked at by itself (focus.ts)
      this.en.scene.add(o3); this.en.casters.push(o3); this.made[k] = o3; this.apply();
    } catch (e) { console.warn('stages:', e); setTimeout(() => { this.making.delete(k); if (this.on) this.apply(); }, 8000); }
  }
  /** Gives the building tiles in view their years, a few files at a time. */
  private frame() {
    if (!this.on) return;
    for (const t of this.en.city.buildingTiles()) {
      if (this.flying >= 8) return; const g = (t.objs[0] as THREE.Mesh).geometry; if (this.ways.has(g)) continue; this.ways.set(g, 1); this.flying++;
      read(`city/y/${t.kind}/${t.tx}_${t.ty}.bin?v=${this.index.v}`).then((b) => {
        const d = new DataView(b); if (d.getUint32(0) !== 0x4c425931) throw new Error('unknown years format'); // "LBY1"
        const n = d.getUint32(4, true), m = d.getUint32(8, true), runs = new Uint32Array(b, 12, n), y = new Uint8Array(b, 12 + 4 * n, n), kind = new Uint8Array(b, 12 + 5 * n, n), total = g.getAttribute('pos4').count, a = new Uint8Array(total * 4); let o = 0;
        for (let i = 0; i < n; i++) for (let e = o + runs[i]; o < e; o++) { a[o * 4] = y[i]; a[o * 4 + 1] = kind[i]; }
        if (o !== total) throw new Error('years made from another bake of this tile'); const at = new THREE.BufferAttribute(a, 4, true); for (const x of t.objs) (x as THREE.Mesh).geometry.setAttribute('era', at);
        if (m) this.marks.set(t.key, { rows: new Uint8Array(b, 12 + 6 * n, m), kinds: new Uint8Array(b, 12 + 6 * n + m, m) }); this.en.sDirty = true;
      }).catch((e) => console.warn('years:', t.key, e)).finally(() => { this.flying--; });
    }
  }
  /** What is known of the year of a building picked from the map (tiles.ts pick); null before its tile's years are in. */
  known(id: string): Known | null { const [key, row] = id.split(':'), m = this.marks.get(key); return m && m.kinds[+row] < 3 ? { year: m.rows[+row] ? m.rows[+row] + ERA_BASE : 0, kind: m.kinds[+row] } : null; }
  /** Whether a building is up in the year shown, for a click to find it. */
  private standing(key: string, row: number): boolean { if (this.year === null) return true; const m = this.marks.get(key); return !m || m.kinds[row] === 0 || m.kinds[row] === 3 || m.rows[row] + ERA_BASE <= this.year; }
}
