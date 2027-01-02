import * as THREE from 'three';
import { MOVING, type CityEvent, type Entity } from '../../../shared/model.ts';
import { toX, toZ } from '../../../shared/geo.ts';
import { COMMON_FRAG, COMMON_VERT, U } from '../engine/env.ts';
import type { Engine } from '../engine/engine.ts';
import { LAYERS, layerOfEntity, layerOfEvent, type Layer } from './layers.ts';
import type { Live } from './store.ts';
import type { Fleet } from './fleet.ts';
import { Cells } from './cells.ts';
import { Drape, NEARER } from './drape.ts';

const ICONS: Record<string, string> = {
  train: 'M8 5h8a2 2 0 0 1 2 2v7a2 2 0 0 1-2 2H8a2 2 0 0 1-2-2V7a2 2 0 0 1 2-2zM6 11h12M9 13.6v.1M15 13.6v.1M9 16l-2 3M15 16l2 3', bus: 'M6 6h12v10H6zM6 11h12M8.5 16v2M15.5 16v2', plane: 'M12 4v16M4 13l8-4 8 4M9 20l3-2 3 2', boat: 'M4 14h16l-3 5H7zM8 14V9h8v5M12 9V5', car: 'M5 15v-3l2-4h10l2 4v3zM5 15v2M19 15v2', T: 'M12 8.200a3.800 3.800 0 1 0 0 7.600a3.800 3.800 0 1 0 0-7.600', alert: 'M12 5l8 14H4zM12 10v4M12 16.4v.2', wave: 'M4 10c2.7-3 5.3 3 8 0s5.3 3 8 0M4 15c2.7-3 5.3 3 8 0s5.3 3 8 0', anchor: 'M12 8v11M8 11h8M5 14c0 3 3 5 7 5s7-2 7-5M12 8a1.6 1.6 0 1 0 0-3.2A1.6 1.6 0 0 0 12 8', star: 'M12 4l2 6 6 2-6 2-2 6-2-6-6-2 6-2z', cloud: 'M7 16a3.5 3.5 0 0 1 0-7 5 5 0 0 1 9.5 1A3 3 0 0 1 17 16z', camera: 'M5 8h9v8H5zM14 11l5-2.5v7L14 13', cone: 'M10.5 5h3l4 13h-11zM9 13h6M4.5 18.5h15', bike: 'M7.5 18a3 3 0 1 0 0-6 3 3 0 0 0 0 6zM16.500 18a3 3 0 1 0 0-6 3 3 0 0 0 0 6zM7.500 15l3-6h4l2 6M10.500 9l2.500 6', bolt: 'M13 4l-6 9h5l-1 7 6-9h-5z', dot: 'M12 10.200a1.800 1.800 0 1 0 0 3.600a1.800 1.800 0 1 0 0-3.600', ball: 'M12 5a7 7 0 1 0 0 14 7 7 0 0 0 0-14zM8 6.500c3 3 3 8 0 11M16 6.500c-3 3-3 8 0 11', note: 'M9 17V6l8-1.500V15M9 17a2 2 0 1 1-4 0 2 2 0 0 1 4 0zM17 15a2 2 0 1 1-4 0 2 2 0 0 1 4 0', book: 'M12 7c-2-1.500-5-1.500-7-1v11c2-.5 5-.5 7 1 2-1.500 5-1.500 7-1V6c-2-.5-5-.5-7 1zM12 7v11', flag: 'M7 19V5l10 3-10 4', venue: 'M5 18V10l7-5 7 5v8M9 18v-6M15 18v-6M4 18.500h16', art: 'M12 5l6 7-6 7-6-7z', crane: 'M8 19V5M5 8h14M8 5l8 3M16 8v5M5.500 19h5', gavel: 'M7 18h10M9 15l6-6M12 6l5 5', bird: 'M4 13c4 0 4-5 8-5 2 0 3 1 4 2l4 0-3 2c0 4-4 6-8 5', sensor: 'M12 19v-8M8.500 11.500a5 5 0 1 1 7 0M12 8.200v.2',
  // appended, so every icon above keeps its place in the atlas
  walk: 'M12 7a1.500 1.500 0 1 0 0-3 1.500 1.500 0 0 0 0 3zM12 9v5l-2.500 5M12 14l2.500 5M8.500 12.500l3.500-3.500 3.500 3.500', P: 'M9.500 19V5h3.500a3.800 3.800 0 0 1 0 7.600H9.500',
};
const NAMES = Object.keys(ICONS), AT = 8, CELL = 64;
function atlas() { const c = document.createElement('canvas'); c.width = AT * CELL; c.height = Math.ceil(NAMES.length / AT) * CELL; const g = c.getContext('2d')!; g.strokeStyle = '#fff'; g.lineWidth = 2; g.lineCap = g.lineJoin = 'round'; NAMES.forEach((n, i) => { g.save(); g.translate((i % AT) * CELL, Math.floor(i / AT) * CELL); g.scale(CELL / 24, CELL / 24); g.stroke(new Path2D(ICONS[n])); g.restore(); }); const t = new THREE.CanvasTexture(c); t.flipY = false; t.generateMipmaps = true; t.minFilter = THREE.LinearMipmapLinearFilter; t.colorSpace = THREE.NoColorSpace; return { t, w: AT, h: Math.ceil(NAMES.length / AT) }; }
export const iconPath = (n: string) => ICONS[n] ?? ICONS.dot;

export interface Mark { /** overrides the layer's zoom threshold */ far?: number; id: string; x: number; y: number; z: number; lift: number; size: number; color: THREE.Color; icon: number; layer: Layer; e?: Entity; ev?: CityEvent; state: number; fill: number; n: number; a: number;
  /** how far it has turned from a medallion (0) into a dot (1); whether its ground (a bridge's deck, maybe) is known; where it is on screen; a dot's distance from the eye */
  d: number; dk?: boolean; sx?: number; sy?: number; dz?: number }
const MAX = 6000;
/** A dot: a ball resting on the ground, a few pixels wide whatever the zoom, which whatever stands nearer the eye hides. iPos.w is
 *  the quad's half-width in pixels, a pixel more than the dot's, for its edge to blur into. Its depth is taken from a point its
 *  own radius nearer the eye, so that a wall just behind it does not cut it. */
const DOT_VS = /* glsl */ `attribute vec4 iPos,iCol; uniform vec2 uRes; varying vec2 vU; varying vec4 vC; varying float vE;
void main(){ float s=iPos.w; vU=position.xy; vC=iCol; vE=(s-1.)/s;
  vec4 v=viewMatrix*vec4(iPos.xyz,1.); float w=-v.z, r=(s-1.)*2.*w/(uRes.y*projectionMatrix[1][1]); v.xyz-=normalize(v.xyz)*min(r,w*.5);
  vec4 p=projectionMatrix*v; p.xy+=position.xy*s*2./uRes*p.w; gl_Position=p; }`;
/** the layer's colour, plain, a little darker at its edge */
const DOT_FS = /* glsl */ `precision highp float; uniform float uNight; varying vec2 vU; varying vec4 vC; varying float vE;
void main(){ float d=length(vU), aa=fwidth(d), k=1.-smoothstep(vE-aa,vE,d); if(k<.01) discard;
  gl_FragColor=vec4(vC.rgb*mix(1.,.75,smoothstep(vE*.5,vE,d))*mix(1.1,.6,uNight),k*vC.a); }`;
/** A medallion: a disc facing the eye, iPos.w pixels across its radius, raised iLift metres on its stem above where it stands. It is
 *  hidden where whatever is drawn at the disc stands nearer the eye than that spot on the ground (taken a few metres nearer the eye,
 *  for the road it stands on not to hide it), so that a disc raised high on its stem, zoomed out, still counts as behind the tower in
 *  front of its street. Seen hidden (uBehind) it is no wider than a main road, 20 metres, unless it is the selected one. */
const MED_VS = /* glsl */ `attribute vec4 iPos,iCol,iInf; attribute float iLift; uniform vec2 uRes; uniform float uBehind; varying vec2 vU; varying vec4 vC,vI;
void main(){ vU=position.xy; vC=iCol; vI=iInf; float s=iPos.w;
  vec4 v=viewMatrix*vec4(iPos.xyz,1.), g=viewMatrix*vec4(iPos.xyz-vec3(0.,iLift,0.),1.); float w=-v.z, m=2.*w/(uRes.y*projectionMatrix[1][1]);
  float gw=-g.z; g.xyz-=normalize(g.xyz)*min(4.+gw*.003,gw*.5); vec4 q=projectionMatrix*g;
  if(uBehind>.5&&iInf.z<.5) s=min(s,10./m);
  vec4 p=projectionMatrix*v; p.xy+=position.xy*s*2./uRes*p.w; p.z=clamp(q.z/q.w,-1.,1.)*p.w; gl_Position=p; }`;
/** Small glyph medallions on hairline stems, shown progressively with zoom; some layers' are dots on the ground until near. */
export class World {
  marks = new Map<string, Mark>(); private geo = new THREE.InstancedBufferGeometry(); private mat: THREE.ShaderMaterial; private stem: THREE.LineSegments; private order: Mark[] = []; private dirty = true; selected: string | null = null; hover: string | null = null; group = new THREE.Group(); beams: THREE.InstancedMesh; private beamList: { x: number; y: number; z: number; c: THREE.Color; r: number; h: number }[] = []; activeVenues = new Map<string, CityEvent[]>(); venues = new Map<string, Entity>(); paths: THREE.LineSegments; shown: Mark[] = []; private dots = new THREE.InstancedBufferGeometry(); private grounds = new Map<string, number>(); private hid = new Map<string, boolean>(); playback = false; time = () => this.live.now();
  constructor(private en: Engine, private live: Live, private fleet: Fleet) { this.drape = new Drape(en.city);
    en.scene.add(this.group); const a = atlas(), q = new THREE.PlaneGeometry(2, 2); this.geo.index = q.index; this.geo.setAttribute('position', q.getAttribute('position')); for (const [k, n] of [['iPos', 4], ['iCol', 4], ['iInf', 4], ['iLift', 1]] as const) { const b = new THREE.InstancedBufferAttribute(new Float32Array(MAX * n), n); b.setUsage(THREE.DynamicDrawUsage); this.geo.setAttribute(k, b); }
    this.mat = new THREE.ShaderMaterial({ transparent: true, depthWrite: false, uniforms: { ...U, uBehind: { value: 0 }, uAtlas: { value: a.t }, uGrid: { value: new THREE.Vector2(a.w, a.h) }, uRes: { value: new THREE.Vector2(1, 1) } }, vertexShader: MED_VS,
      fragmentShader: `precision highp float; uniform sampler2D uAtlas; uniform vec2 uGrid; uniform float uNight,uLamps,uTime,uBehind; varying vec2 vU; varying vec4 vC,vI; void main(){ float d=length(vU); float aa=fwidth(d); float disc=1.-smoothstep(.80-aa,.80,d); float rim=1.-smoothstep(.93-aa,.93,d); float halo=0.; if(vI.w>.5){ halo=(1.-smoothstep(.75,1.,d))*(.5+.5*sin(uTime*3.)); } if(rim<.01&&halo<.01) discard; vec2 uv=(vU*vec2(1.,-1.)*.82*.5+.5); vec2 cell=vec2(mod(vI.x,uGrid.x),floor(vI.x/uGrid.x)); float ic=texture2D(uAtlas,(cell+clamp(uv,.02,.98))/uGrid).r; vec3 paper=mix(vec3(.93,.91,.86),vec3(.16,.17,.19),uNight*.0); float sel=vI.z; vec3 base=mix(paper,vC.rgb,max(sel,step(.5,vI.w))); vec3 ink=mix(vC.rgb*.8,vec3(1.),max(sel,step(.5,vI.w))); float ang=atan(vU.x,vU.y)/6.2832+.5; ang=fract(ang+.5); float arc=vI.y>=0.?step(ang,vI.y):1.; vec3 ringc=mix(vec3(.72,.70,.66),vC.rgb,arc); vec3 c=mix(ringc,base,disc); c=mix(c,ink,ic*disc); c*=mix(.8,.5,uNight)*mix(1.,1.5,sel); float k=mix(1.,mix(.14,.8,sel),uBehind); c=mix(c,vec3(dot(c,vec3(.3,.59,.11))),uBehind*(1.-sel)*.7); gl_FragColor=vec4(c,max(rim,halo*.5)*vC.a*k); }` });
    const m = new THREE.Mesh(this.geo, this.mat); m.frustumCulled = false; m.renderOrder = 60; this.group.add(m);
    // the same medallions where something nearer the eye stands in front of where they stand: drawn through it, faint, greyed and no wider than a main road, the selected one less faint
    const bm = this.mat.clone(); bm.uniforms = { ...this.mat.uniforms, uBehind: { value: 1 } }; bm.depthFunc = THREE.GreaterDepth; const mb = new THREE.Mesh(this.geo, bm); mb.frustumCulled = false; mb.renderOrder = 60; this.group.add(mb);
    this.dots.index = q.index; this.dots.setAttribute('position', q.getAttribute('position')); for (const k of ['iPos', 'iCol']) { const b = new THREE.InstancedBufferAttribute(new Float32Array(MAX * 4), 4); b.setUsage(THREE.DynamicDrawUsage); this.dots.setAttribute(k, b); }
    const dm = new THREE.Mesh(this.dots, new THREE.ShaderMaterial({ transparent: true, depthWrite: false, uniforms: { ...U, uRes: this.mat.uniforms.uRes }, vertexShader: DOT_VS, fragmentShader: DOT_FS })); dm.frustumCulled = false; dm.renderOrder = 58; this.group.add(dm);
    const sg = new THREE.BufferGeometry(); for (const [k, n] of [['position', 3], ['col', 4]] as const) { const b = new THREE.BufferAttribute(new Float32Array(MAX * 2 * n), n); b.setUsage(THREE.DynamicDrawUsage); sg.setAttribute(k, b); } const lm = new THREE.ShaderMaterial({ transparent: true, depthWrite: false, vertexShader: 'attribute vec4 col; varying vec4 vC; void main(){ vC=col; gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.); gl_Position.z-=.0008*gl_Position.w; }', fragmentShader: 'precision highp float; varying vec4 vC; void main(){ gl_FragColor=vC; }' }); this.stem = new THREE.LineSegments(sg, lm); this.stem.frustumCulled = false; this.stem.renderOrder = 59; this.group.add(this.stem);
    const pg = new THREE.BufferGeometry(); const pm = lm.clone(); pm.vertexShader = `attribute vec4 col; varying vec4 vC; ${NEARER} void main(){ vC=col; gl_Position=projectionMatrix*nearer(modelViewMatrix*vec4(position,1.)); }`; this.paths = new THREE.LineSegments(pg, pm); this.paths.frustumCulled = false; this.paths.renderOrder = 42; this.group.add(this.paths);
    const cg = new THREE.CylinderGeometry(1, 0.55, 1, 28, 1, true); cg.translate(0, 0.5, 0); this.beams = new THREE.InstancedMesh(cg, new THREE.ShaderMaterial({ transparent: true, depthWrite: false, side: THREE.DoubleSide, blending: THREE.AdditiveBlending, uniforms: { ...U }, vertexShader: COMMON_VERT + 'varying vec3 vP; varying vec3 vC; varying vec3 vW; void main(){ vP=position; vC=instanceColor; vec4 w=modelMatrix*instanceMatrix*vec4(position,1.); vW=w.xyz; gl_Position=projectionMatrix*viewMatrix*w; }', fragmentShader: COMMON_FRAG + 'varying vec3 vP; varying vec3 vC; varying vec3 vW; void main(){ float a=atan(vP.x,vP.z); float s=.55+.45*sin(a*3.+uTime*.35+vW.x*.01)*sin(a*5.-uTime*.22); float f=pow(clamp(1.-vP.y,0.,1.),1.7); gl_FragColor=vec4(vC*f*f*s*(.02+.2*uLamps),1.); }' }), 160); this.beams.frustumCulled = false; this.beams.renderOrder = 50; this.beams.setColorAt(0, new THREE.Color()); this.group.add(this.beams);
    live.onStatic.push(() => (this.dirty = true)); live.onEvents.push(() => (this.dirty = true)); setInterval(() => (this.dirty = true), 30000);
  }
  invalidate() { this.dirty = true; }
  private cols = new Map<string, THREE.Color>(); private col(s: string) { let c = this.cols.get(s); if (!c) this.cols.set(s, (c = new THREE.Color(s))); return c; }
  isLive(ev: CityEvent, t: number) { if (ev.props.state === 'live') return true; if (!ev.start) return false; const end = ev.end && ev.end > ev.start ? ev.end : ev.start + (ev.kind === 'sports' ? 3 : 2.5) * 3600e3; return t > ev.start - 45 * 60e3 && t < end && end - ev.start < 26 * 3600e3; }
  private rebuild() {
    this.dirty = false; const t = this.time(), old = this.marks; this.marks = new Map(); this.activeVenues.clear(); this.venues.clear();
    this.roads = []; const line = (path: any, c: THREE.Color, a: number) => { if (Array.isArray(path) && path.length > 1) this.roads.push({ path, c, a }); };
    for (const e of this.live.entities.values()) if (e.kind === 'venue') this.venues.set(String(e.props.venue), e);
    const cells = new Cells();
    const put = (id: string, lat: number, lon: number, l: Layer, o: Partial<Mark>) => { const x = toX(lon), z = toZ(lat), c = cells.place(id, x, z, l.id, o.e?.basis === 'observed', this.selected); if (!c) return; if (c.drop) this.marks.delete(c.drop); const g = l.dot === undefined ? undefined : this.grounds.get(`${Math.round(x)},${Math.round(z)}`), y = g ?? Math.max(this.en.city.height(x, z), 0); this.marks.set(id, { id, x, y, z, lift: c.lift, size: 9.5, color: this.col(l.color), icon: NAMES.indexOf(l.icon), layer: l, state: 0, fill: -1, n: 1, a: old.get(id)?.a ?? 0, d: old.get(id)?.d ?? (l.dot !== undefined && this.en.mpp > l.dot ? 1 : 0), dk: g !== undefined, ...o }); };
    for (const e of this.live.entities.values()) { if (MOVING.has(e.kind)) continue; const l = layerOfEntity(e); if (!l) continue; if (!l.on && e.id !== this.selected) continue; const p = e.props as any; if (e.kind === 'roadsegment') { line(p.path, this.col(p.ratio > 0.85 ? '#5f9a5d' : p.ratio > 0.6 ? '#d9b02b' : p.ratio > 0.35 ? '#d9772b' : '#b8322b'), 0.8); continue; } const o: Partial<Mark> = { e }; if (e.kind === 'bikeshare') { o.fill = p.capacity ? Math.min(1, (p.bikes ?? 0) / p.capacity) : 0; o.size = 7.5; } if (e.kind === 'station') { const c = this.col(/^#[0-9a-f]{6}$/i.test(p.color ?? '') ? p.color : '#3a3f45'); o.color = Math.min(c.r, c.g, c.b) > 0.6 ? this.col('#3a3f45') : c; o.size = p.lines?.length > 1 ? 9.5 : 8.5; } if (e.kind === 'venue') o.size = 8.5; if (e.kind === 'ev' || e.kind === 'art') o.size = 8; if (e.kind === 'parking') { o.icon = NAMES.indexOf('P'); o.fill = p.free + p.occupied ? p.free / (p.free + p.occupied) : 0; o.size = 7.5; } put(e.id, e.lat, e.lon, l, o); }
    this.beamList = [];
    for (const ev of this.live.events.values()) {
      if (!this.playback && ev.end && ev.end < t - 3600e3 && ev.basis === 'scheduled') continue; const l = layerOfEvent(ev); if (!l) continue; const live = this.isLive(ev, t), v = ev.props.venue ? this.venues.get(String(ev.props.venue)) : undefined, lat = ev.lat ?? v?.lat, lon = ev.lon ?? v?.lon;
      if (live && v) { const a = this.activeVenues.get(String(ev.props.venue)) ?? []; a.push(ev); this.activeVenues.set(String(ev.props.venue), a); if (l.on && ['sports', 'concert', 'theater', 'festival', 'fireworks'].includes(ev.kind) && a.length === 1) { const x = toX(v.lon), z = toZ(v.lat), cap = Number(v.props.capacity) || 1500; this.beamList.push({ x, z, y: this.en.city.height(x, z), c: this.col(ev.kind === 'sports' ? '#ffe2b0' : ev.kind === 'concert' ? '#e07ac0' : '#f0b070'), r: 22 + Math.sqrt(cap) * 0.55, h: 110 + Math.sqrt(cap) * 2.2 }); } }
      if (!l.on && ev.id !== this.selected) continue; const pth = (ev.props as any).path ?? (ev.props as any).polygon; if (pth && l.id !== 'weatheralerts' && (ev.id === this.selected || (!['marine', 'fireworks', 'community', 'port-call'].includes(ev.kind) && (!ev.start || ev.start < t + 3 * 3600e3)))) line(pth, this.col(l.color), 0.75); if (lat == null || lon == null) continue; if (['sports', 'concert', 'theater', 'film', 'museum', 'lecture', 'university', 'community', 'market', 'festival'].includes(ev.kind) && ev.start && (ev.start > t + 20 * 3600e3)) continue; put(ev.id, lat, lon, l, { ev, state: live || ev.severity >= 2 ? 1 : 0, size: l.icon === 'dot' && !live && ev.severity < 2 ? 6.5 : 9, far: ev.kind === 'elevator-outage' ? 1.5 : ev.kind === 'transit-alert' && ev.severity < 2 ? 2.4 : undefined });
    }
    this.layRoads();
    const M = new THREE.Matrix4(); this.beamList.slice(0, 160).forEach((b, i) => { M.makeScale(b.r, b.h, b.r).setPosition(b.x, b.y, b.z); this.beams.setMatrixAt(i, M); this.beams.setColorAt(i, b.c); }); this.beams.count = Math.min(160, this.beamList.length); this.beams.instanceMatrix.needsUpdate = true; if (this.beams.instanceColor) this.beams.instanceColor.needsUpdate = true;
    this.order = [...this.marks.values()].sort((a, b) => b.state - a.state);
  }
  /** the lines along roads, and what lays them on the land (drape.ts) */ private roads: { path: [number, number][]; c: THREE.Color; a: number }[] = []; private drape: Drape; private built = -1; private laidAt = 0;
  private layRoads() {
    const A = this.roads.map((r) => this.drape.lay(r.path)), n = A.reduce((k, p) => k + Math.max(0, p.length / 3 - 1), 0), P = new Float32Array(n * 6), C = new Float32Array(n * 8); let o = 0;
    A.forEach((p, i) => { const { c, a } = this.roads[i]; for (let k = 0; k + 5 < p.length; k += 3, o++) { for (let j = 0; j < 6; j++) P[o * 6 + j] = p[k + j]; P[o * 6 + 1] += 2.5; P[o * 6 + 4] += 2.5; for (const q of [0, 4]) { C[o * 8 + q] = c.r; C[o * 8 + q + 1] = c.g; C[o * 8 + q + 2] = c.b; C[o * 8 + q + 3] = a; } } });
    this.paths.geometry.dispose(); const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.BufferAttribute(P, 3)); g.setAttribute('col', new THREE.BufferAttribute(C, 4)); this.paths.geometry = g; this.paths.visible = n > 0;
  }
  /** Where a dot layer's mark stands: on the deck of a bridge or viaduct drawn there, else on the ground. Undefined until the
   *  ground's tile is loaded; remembered after. */
  private ground(x: number, z: number): number | undefined {
    const k = `${Math.round(x)},${Math.round(z)}`; let y = this.grounds.get(k); if (y !== undefined) return y;
    const d = this.en.city.deck(x, z); if (d === undefined) return undefined; y = Math.max(this.en.city.height(x, z), 0, d ?? 0); this.grounds.set(k, y); return y;
  }
  /** scratch, kept from frame to frame */ private p = new THREE.Vector3(); private v = new THREE.Vector3(); private q = new THREE.Vector3(); private occ = new Map<number, Mark>();
  update(dt: number) {
    if (this.dirty) this.rebuild();
    // tiles that came since bring the heights and the bridges under the lines that cross them
    else if (this.built !== this.en.city.built && performance.now() - this.laidAt > 700) { this.built = this.en.city.built; this.laidAt = performance.now(); if (this.roads.some((r) => this.drape.stale(r.path))) this.layRoads(); }
    const mpp = this.en.mpp, fr = this.en.frustum, p = this.p, v = this.v, cam = this.en.rig.cam, W = this.en.canvas.clientWidth, H = this.en.canvas.clientHeight; this.mat.uniforms.uRes.value.set(W, H); const A = this.geo.getAttribute('iPos') as THREE.InstancedBufferAttribute, B = this.geo.getAttribute('iCol') as THREE.InstancedBufferAttribute, I = this.geo.getAttribute('iInf') as THREE.InstancedBufferAttribute, L = this.geo.getAttribute('iLift') as THREE.InstancedBufferAttribute, sp = this.stem.geometry.getAttribute('position') as THREE.BufferAttribute, sc = this.stem.geometry.getAttribute('col') as THREE.BufferAttribute; let n = 0; this.shown.length = 0; const occ = this.occ; occ.clear();
    const DA = this.dots.getAttribute('iPos') as THREE.InstancedBufferAttribute, DB = this.dots.getAttribute('iCol') as THREE.InstancedBufferAttribute, perPx = (2 * Math.tan((cam.fov * Math.PI) / 360)) / H; let nd = 0, looked = 0;
    for (const m of this.order) {
      const far = (m.far ?? m.layer.far) * (m.state ? 2.6 : 1), want = m.id === this.selected || mpp < far ? 1 : 0, dl = m.layer.dot, dw = dl !== undefined && m.id !== this.selected && mpp > dl ? 1 : 0;
      if (dl !== undefined && !m.dk && want && looked < 8) { looked++; const y = this.ground(m.x, m.z); if (y !== undefined) { m.y = y; m.dk = true; } }
      p.set(m.x, m.y, m.z); if (!want && m.a <= 0.01) continue; if (!fr.containsPoint(p)) { m.a = want; m.d = dw; continue; }
      m.d = Math.abs(dw - m.d) < 0.01 ? dw : m.d + (dw - m.d) * Math.min(1, dt * 8); const big = m.id === this.selected || m.id === this.hover;
      if (m.d < 1) {
        // four-fifths beyond three-fifths of the layer's reach, and past its reach (live ones are drawn further) smaller still, down to about half that;
        // the hovered or selected one a fifth larger about its own centre, its stem as long as before
        const reach = m.far ?? m.layer.far; const base = m.size * (mpp > reach * 0.6 ? 0.8 * Math.min(1, Math.max(0.55, (reach / mpp) ** 0.7)) : 1), size = base * (big ? 1.2 : 1), lift = (base * 1.1 + 5) * mpp * m.lift; p.y += lift; const q = this.q.copy(p).project(cam), sx = ((q.x + 1) / 2) * W, sy = ((1 - q.y) / 2) * H; const key = Math.round(sx / (base * 1.9)) * 4096 + Math.round(sy / (base * 1.9)); let a = want; const o = occ.get(key); if (o && !big) { a = 0; o.n++; } else { occ.set(key, m); m.n = 1; } m.a += (a - m.a) * Math.min(1, dt * 8);
        if (m.a >= 0.02 && n < MAX) { const k = m.a * (1 - m.d); A.setXYZW(n, p.x, p.y, p.z, size); B.setXYZW(n, m.color.r, m.color.g, m.color.b, k); I.setXYZW(n, m.icon, m.fill, big ? 1 : 0, m.state); L.setX(n, lift); sp.setXYZ(n * 2, m.x, m.y, m.z); sp.setXYZ(n * 2 + 1, p.x, p.y, p.z); sc.setXYZW(n * 2, m.color.r, m.color.g, m.color.b, 0); sc.setXYZW(n * 2 + 1, 0.9, 0.88, 0.84, k * 0.6); n++; m.sx = sx; m.sy = sy; }
      } else m.a += (want - m.a) * Math.min(1, dt * 8);
      if (m.d > 0 && m.a >= 0.02 && nd < MAX) {
        // a dot, R pixels across its radius, resting on the ground: lifted by its radius in metres at its distance
        const R = m.id === this.hover ? 4.5 : 3; v.set(m.x, m.y, m.z).applyMatrix4(cam.matrixWorldInverse); const r = R * perPx * -v.z; p.set(m.x, m.y + r + 0.5, m.z);
        v.copy(p).applyMatrix4(cam.matrixWorldInverse); m.dz = -v.z * (1 - Math.min(r, -v.z / 2) / v.length()); const q = this.q.copy(p).project(cam);
        DA.setXYZW(nd, p.x, p.y, p.z, R + 1); DB.setXYZW(nd, m.color.r, m.color.g, m.color.b, m.a * m.d); nd++; if (m.d > 0.5) { m.sx = ((q.x + 1) / 2) * W; m.sy = ((1 - q.y) / 2) * H; }
      }
      if (m.a > 0.4 && m.sx !== undefined) this.shown.push(m);
    }
    this.geo.instanceCount = n; for (const a of [A, B, I, L]) { a.clearUpdateRanges(); a.addUpdateRange(0, n * a.itemSize); a.needsUpdate = n > 0; } sp.clearUpdateRanges(); sp.addUpdateRange(0, n * 6); sc.clearUpdateRanges(); sc.addUpdateRange(0, n * 8); sp.needsUpdate = sc.needsUpdate = n > 0; this.stem.geometry.setDrawRange(0, n * 2); this.beams.visible = this.beams.count > 0;
    this.dots.instanceCount = nd; for (const a of [DA, DB]) { a.clearUpdateRanges(); a.addUpdateRange(0, nd * 4); a.needsUpdate = nd > 0; }
  }
  /** The mark under a point in CSS pixels. A dot is hit within 9 pixels, the size of a fingertip, but not where something stands in front of it. */
  pick(x: number, y: number): Mark | null {
    let b: Mark | null = null, bd = 1e9; for (const m of this.shown) { const dot = m.d > 0.5, d = Math.hypot(m.sx! - x, m.sy! - y); if (d < (dot ? 9 : m.size * 1.35) && d < bd && !(dot && this.hidden(m))) { bd = d; b = m; } } return b;
  }
  /** Is a dot hidden by what the last picture drew in front of it? Read from the picture's depth, and remembered until it moves on screen. */
  private hidden(m: Mark): boolean {
    const k = `${m.id}|${Math.round(m.sx!)},${Math.round(m.sy!)}`; let h = this.hid.get(k); if (h !== undefined) return h;
    if (this.hid.size > 256) this.hid.clear(); h = this.en.depthAt(m.sx!, m.sy!) < m.dz! - 0.5; this.hid.set(k, h); return h;
  }
}
export const visibleLayers = () => LAYERS.filter((l) => l.on);
