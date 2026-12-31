/**
 * Fireworks over the city: a show for looking at, switched on from the Light panel and tied to no feed. The first half decides
 * what goes up and when, plain functions; Fireworks draws it. Every star of every shell is one instance of one quad whose path
 * the vertex shader works out from the shell's age, so a frame sends the card a few dozen vectors and nothing else.
 */
import * as THREE from 'three';
import { U } from './env.ts';
import type { Engine } from './engine.ts';
import { toX, toZ } from '../../../shared/geo.ts';
import type { City } from '../../../shared/city.ts';

/** Shells in the air at once, and stars to a shell. */
export const SHELLS = 40, STARS = 190;
/** Metres a shell climbs in its first second squared: a climb of 200 m takes about two seconds, quicker than a real one. */
const CLIMB = 45;
/** Where shells go up from: metres in the city's frame, `y` above the sea. */
export interface Site { x: number; y: number; z: number }
/** 0 a ball of stars, 1 a willow whose gold hangs and falls, 2 a ring, 3 a ball that glitters as it dies */
export type Kind = 0 | 1 | 2 | 3;
export interface Shell { x: number; y: number; z: number; age: number; r: number; life: number; rise: number; kind: Kind; seed: number; colour: readonly [number, number, number] }

const COLOURS = [[1, 0.2, 0.13], [1, 0.52, 0.14], [0.25, 1, 0.36], [0.2, 0.46, 1], [0.72, 0.28, 1], [1, 0.3, 0.6], [0.95, 0.92, 0.85]] as const, GOLD = [1, 0.62, 0.22] as const;
/** Seconds from one swell of the show to the next. */
export const SWELL = 36;
/** How busy the sky is at `t` seconds, 0 to 1: it builds, crowds at the end of each swell, and then is quiet for a breath. */
export const busy = (t: number) => { const k = (t % SWELL) / SWELL; return k < 0.9 ? 0.15 + 0.85 * (k / 0.9) ** 2 : 0; };
/** Seconds until the next shell. */
export const gap = (t: number, r: number) => (1.15 - 0.95 * busy(t)) * (0.6 + 0.8 * r);

export function shell(site: Site, rnd: () => number): Shell {
  const n = rnd(), kind: Kind = n < 0.45 ? 0 : n < 0.65 ? 1 : n < 0.78 ? 2 : 3, r = (kind === 1 ? 85 : 60) + 60 * rnd(), up = 130 + 130 * rnd();
  return { x: site.x + (rnd() - 0.5) * 90, y: site.y + up, z: site.z + (rnd() - 0.5) * 90, age: 0, r, life: kind === 1 ? 4.6 : 2.4 + rnd(), rise: Math.sqrt(up / CLIMB), kind, seed: rnd(), colour: kind === 1 ? GOLD : COLOURS[Math.floor(rnd() * COLOURS.length)] };
}

/** The show: shells sent up while it is on, and those in the air let burn out once it is not. */
export class Show {
  on = false; air: (Shell | null)[] = Array(SHELLS).fill(null); private t = 0; private wait = 0; private last = -1;
  constructor(private sites: Site[], private rnd: () => number = Math.random) {}
  /** whether anything is in the air or about to be */ get alive() { return this.on || this.air.some(Boolean); }
  start() { if (!this.on) { this.on = true; this.t = this.wait = 0; } }
  step(dt: number) {
    this.air.forEach((s, i) => { if (s && (s.age += dt) > s.rise + s.life) this.air[i] = null; });
    if (!this.on || !this.sites.length) return; this.t += dt; this.wait -= dt;
    while (this.wait <= 0) {
      this.wait += gap(this.t, this.rnd()); const slot = this.air.indexOf(null); if (slot < 0) continue;
      // never twice running from one place, where there is another
      let k = Math.floor(this.rnd() * this.sites.length); if (k === this.last) k = (k + 1) % this.sites.length; this.last = k; this.air[slot] = shell(this.sites[k], this.rnd);
    }
  }
}

// ------------------------------------------------------------ the bridge
export type Bridge = NonNullable<NonNullable<City['fireworks']>['bridge']>;
/** A point of the bridge in the city's frame: `s` metres along it from the crown, `t` across it (to the right of its bearing), `y` above the sea. */
export function along(b: Bridge, s: number, t: number, y: number): [number, number, number] {
  const a = (b.bearing * Math.PI) / 180, e = Math.sin(a), n = Math.cos(a); return [toX(b.lon) + e * s + n * t, y, toZ(b.lat) - n * s + e * t];
}
/** Where the fountains stand: along the top chord of both trusses, over the middle three quarters where it is one parabola. The
 *  fourth number is how far from the crown each is, 0 to 1. */
export function fountains(b: Bridge, n = 6): [number, number, number, number][] {
  const out: [number, number, number, number][] = [], reach = b.span * 0.375;
  for (let i = -n; i <= n; i++) for (const side of [-0.5, 0.5]) { const s = (i / n) * reach; out.push([...along(b, s, side * b.gap, b.crown - b.fall * (s / (b.span / 2)) ** 2 + 1), Math.abs(i) / n]); }
  return out;
}
/** The peace sign as lamps, about its centre: a ring, an upright, and two arms from the centre down to the ring. `pitch` metres apart. */
export function peace(r: number, pitch: number): [number, number][] {
  const out: [number, number][] = [], ring = Math.round((2 * Math.PI * r) / pitch), n = Math.floor(r / pitch), d = Math.SQRT1_2;
  for (let i = 0; i < ring; i++) { const a = (i / ring) * 2 * Math.PI; out.push([Math.sin(a) * r, Math.cos(a) * r]); }
  for (let i = -n + 1; i < n; i++) out.push([0, (i / n) * r]);
  for (let i = 1; i < n; i++) for (const e of [-1, 1]) out.push([(e * d * i * r) / n, (-d * i * r) / n]);
  return out;
}
/** The sign hung between the deck and the underside of the crown, just clear of the truss on the right of the bearing. */
export function sign(b: Bridge): [number, number, number][] { const r = (b.under - b.deck) / 2 - 4, y = (b.under + b.deck) / 2; return peace(r, 1.1).map(([u, w]) => along(b, u, b.gap / 2 + 3, y + w)); }

/** Tongues of flame to a fountain. */
const TONGUES = 64;
// Fountains burn for seven seconds in twelve, lit from the crown outward. A tongue belongs to the moment it left the nozzle, so
// one already in the air finishes its flight when the fountain is cut off.
const FLAME_VERT = /* glsl */ `attribute vec4 spot; attribute float n; uniform float uT,uEnd,uPx; varying vec2 vU; varying vec3 vC; varying float vFlash;
float h(float n){ return fract(sin(n*12.9898)*43758.5453); }
void main(){ vU=position.xy*2.; vC=vec3(0.); vFlash=0.; gl_Position=vec4(2.,2.,2.,1.);
  float life=1.05+.5*h(n), c=uT/life+h(n+.31), k=fract(c), t=k*life, born=uT-t, id=n+floor(c)*.173; if(born<0.||born>uEnd||mod(born+12.-spot.w*1.4,12.)>7.) return;
  vec3 d=normalize(vec3(h(id+.5)-.5,2.6,h(id+.9)-.5)); float v=(44.+16.*h(id+.77));
  vec3 p=spot.xyz+d*v*t-vec3(0.,14.*t*t,0.), vel=d*v-vec3(0.,28.*t,0.), a=normalize(vel), z=normalize(cameraPosition-p), x=normalize(cross(a,z));
  float px=uPx*distance(cameraPosition,p), true_=mix(.9,3.4,sqrt(k)), W=max(true_,px*.75), L=W+mix(5.,2.5,k);
  vec3 col=mix(mix(vec3(1.,.86,.5),vec3(1.,.42,.08),smoothstep(0.,.35,k)),vec3(.75,.09,.02),smoothstep(.4,1.,k)); vC=col*1.15*pow(1.-k,1.2)*(true_/W);
  gl_Position=projectionMatrix*viewMatrix*vec4(p+a*position.y*2.*L+x*position.x*2.*W,1.); }`;
const SIGN_VERT = /* glsl */ `attribute vec3 spot; attribute float n; uniform float uT,uLit,uPx; varying vec2 vU; varying vec3 vC; varying float vFlash;
void main(){ vU=position.xy*2.; vFlash=1.; vec3 z=normalize(cameraPosition-spot), x=normalize(cross(vec3(0.,1.,0.),z)), y=cross(z,x); float W=max(1.5,uPx*distance(cameraPosition,spot)*1.6);
  vC=vec3(1.,.93,.78)*3.4*uLit*(.9+.1*sin(uT*2.+n*.4)); gl_Position=projectionMatrix*viewMatrix*vec4(spot+(x*position.x+y*position.y)*2.*W,1.); }`;

const VERT = /* glsl */ `
#define STARS ${STARS}
uniform vec4 uP[${SHELLS}],uQ[${SHELLS}],uC[${SHELLS}]; uniform float uPx,uFogDen,uFocusDist,uHaze; varying vec2 vU; varying vec3 vC; varying float vFlash;
float h(float n){ return fract(sin(n*12.9898)*43758.5453); }
// a star's place t seconds after the burst: thrown out, slowed by the air, and falling
vec3 at(vec3 d,float r,float fall,float t){ t=max(t,0.); return d*r*(1.-exp(-2.6*t))-vec3(0.,fall*t*t/(1.+.35*t),0.); }
void main(){
  int s=gl_InstanceID/STARS, n=gl_InstanceID-s*STARS; vec4 P=uP[s],Q=uQ[s],C=uC[s]; float i=float(n), id=i+Q.w*977., rise=C.w, t=P.w-rise;
  vU=position.xy*2.; vC=vec3(0.); vFlash=0.; gl_Position=vec4(2.,2.,2.,1.); if(P.w<0.||t>Q.y) return;
  vec3 a,b,col=C.rgb; float wide=Q.x*.008, lum;
  if(t<0.){
    // climbing: a short tail of sparks
    if(n>7) return; float u=P.w-i*.035; if(u<0.) return; float H=rise*rise*${CLIMB.toFixed(1)}, k=1.-u/rise, j=1.-max(u-.03,0.)/rise; vec3 lean=vec3(h(Q.w*91.)-.5,0.,h(Q.w*57.)-.5)*50.;
    a=P.xyz-vec3(0.,H*k*k,0.)-lean*k; b=P.xyz-vec3(0.,H*j*j,0.)-lean*j; col=vec3(1.,.66,.32); lum=1.5*(1.-i*.125); wide=.45;
  } else if(n==0){
    // the burst itself: a soft round light, gone in a third of a second
    vec3 c=P.xyz; float R=Q.x*.55; vec3 z=normalize(cameraPosition-c), x=normalize(cross(vec3(0.,1.,0.),z)), y=cross(z,x); vFlash=1.; vC=mix(col,vec3(1.),.5)*exp(-t*11.)*1.2; gl_Position=projectionMatrix*viewMatrix*vec4(c+(x*position.x+y*position.y)*2.*R,1.); return;
  } else {
    float w=h(id)*2.-1., p=h(id+.37)*6.2832; vec3 d=vec3(sqrt(1.-w*w)*vec2(cos(p),sin(p)),w).xzy; float r=Q.x*(.86+.2*h(id+.71)), fall=3.5, trail=.16; int kind=int(Q.z+.5);
    if(kind==1){ fall=9.; trail=.6; d.y=d.y*.8+.15; }
    if(kind==2){ vec3 up=normalize(vec3(h(Q.w*13.)-.5,.8,h(Q.w*29.)-.5)), x=normalize(cross(up,vec3(0.,0.,1.))); d=x*cos(p)+cross(up,x)*sin(p); r=Q.x; }
    a=P.xyz+at(d,r,fall,t); b=P.xyz+at(d,r,fall,t-trail); float k=t/(Q.y*(.75+.25*h(id+.13)));
    if(k>1.) return; lum=pow(1.-k,1.4)*(kind==1?2.2:3.2);
    col=mix(vec3(1.,.95,.85),col,smoothstep(0.,.12,k)); if(kind==1) col=mix(col,vec3(1.,.3,.07),k*.7); if(kind==0&&h(Q.w*71.)>.6) col=mix(col,col.brg,smoothstep(.35,.5,k));
    if(kind==3){ float g=smoothstep(.35,.55,k); col=mix(col,vec3(1.,.9,.7),g); lum*=mix(1.,3.*step(.62,h(floor(t*11.+h(id)*11.)+id)),g); }
  }
  // never thinner than a pixel and a half: what it lacks in width it gives up in light
  vec3 to=cameraPosition-a; float D=length(to), px=uPx*D, W=max(wide,px*.75), L=length(a-b); vec3 dir=L>1e-3?(a-b)/L:vec3(0.,1.,0.), side=cross(dir,to/D); side/=max(length(side),1e-3);
  lum*=sqrt(wide/W)*exp(-max(0.,D-uFocusDist*.8)*uFogDen)*(1.-uHaze*.7); vC=col*lum;
  gl_Position=projectionMatrix*viewMatrix*vec4(mix(b,a,position.y+.5)+dir*position.y*2.*W+side*position.x*2.*W,1.);
}`;
const FRAG = /* glsl */ `varying vec2 vU; varying vec3 vC; varying float vFlash;
void main(){ float e=vFlash>.5?pow(max(1.-length(vU),0.),2.):(1.-vU.x*vU.x)*smoothstep(-1.,.8,vU.y)*smoothstep(1.,.8,vU.y); gl_FragColor=vec4(vC*max(e,0.),max(e,0.)); }`;

/** A quad drawn `n` times, adding its light to what is behind it. */
function lights(en: Engine, n: number, vertexShader: string, uniforms: Record<string, THREE.IUniform>, attrs: Record<string, [Float32Array, number]> = {}) {
  const q = new THREE.PlaneGeometry(1, 1), g = new THREE.InstancedBufferGeometry(); g.index = q.index; g.setAttribute('position', q.getAttribute('position')); g.instanceCount = n;
  for (const [k, [a, size]] of Object.entries(attrs)) g.setAttribute(k, new THREE.InstancedBufferAttribute(a, size));
  const m = new THREE.Mesh(g, new THREE.ShaderMaterial({ transparent: true, depthWrite: false, side: THREE.DoubleSide, blending: THREE.CustomBlending, blendSrc: THREE.OneFactor, blendDst: THREE.OneFactor, uniforms, vertexShader, fragmentShader: FRAG }));
  m.frustumCulled = false; m.renderOrder = 65; m.visible = false; en.scene.add(m); en.glows.push(m); return m;
}

export class Fireworks {
  on = false; show: Show; private shells: THREE.Mesh; private bridge: { flames: THREE.Mesh; sign: THREE.Mesh } | null = null;
  private u = { uP: { value: [] as THREE.Vector4[] }, uQ: { value: [] as THREE.Vector4[] }, uC: { value: [] as THREE.Vector4[] } };
  /** the bridge's: seconds since the fountains were lit, when they were cut off, and how far the sign is lit, 0 to 1 */
  private b = { uT: { value: 0 }, uEnd: { value: -1 }, uLit: { value: 0 }, uPx: U.uPx };
  constructor(en: Engine, sites: Site[], bridge?: Bridge) {
    this.show = new Show(sites); for (const a of Object.values(this.u)) for (let i = 0; i < SHELLS; i++) a.value.push(new THREE.Vector4(0, 0, 0, -1));
    this.shells = lights(en, SHELLS * STARS, VERT, { uPx: U.uPx, uFogDen: U.uFogDen, uFocusDist: U.uFocusDist, uHaze: U.uHaze, ...this.u }); if (!bridge) return;
    const F = fountains(bridge).flatMap((f) => Array.from({ length: TONGUES }, () => f)), S = sign(bridge), count = (n: number): [Float32Array, number] => [Float32Array.from({ length: n }, (_, i) => i), 1];
    this.bridge = { flames: lights(en, F.length, FLAME_VERT, this.b, { spot: [new Float32Array(F.flat()), 4], n: count(F.length) }), sign: lights(en, S.length, SIGN_VERT, this.b, { spot: [new Float32Array(S.flat()), 3], n: count(S.length) }) };
  }
  /** whether anything is still to be seen */ get alive() { return this.on || this.show.alive || !!(this.bridge?.flames.visible || this.bridge?.sign.visible); }
  update(dt: number) {
    if (this.on) this.show.start(); else this.show.on = false; this.show.step(dt); if (this.bridge) this.dress(dt, this.bridge.flames, this.bridge.sign); if (!(this.shells.visible = this.show.alive)) return;
    const { uP, uQ, uC } = this.u; this.show.air.forEach((s, i) => { if (!s) { uP.value[i].w = -1; return; } uP.value[i].set(s.x, s.y, s.z, s.age); uQ.value[i].set(s.r, s.life, s.kind, s.seed); uC.value[i].set(...s.colour, s.rise); });
  }
  /** The fountains and the sign: lit with the show; the last flames finish and the sign fades when it stops. */
  private dress(dt: number, flames: THREE.Mesh, sign: THREE.Mesh) {
    const b = this.b; if (this.on && !flames.visible) b.uT.value = 0; b.uT.value += dt; if (this.on) b.uEnd.value = b.uT.value;
    b.uLit.value = Math.min(1, Math.max(0, b.uLit.value + (this.on ? dt / 2 : -dt / 1.2))); sign.visible = b.uLit.value > 0; flames.visible = this.on || b.uT.value - b.uEnd.value < 2;
  }
}
