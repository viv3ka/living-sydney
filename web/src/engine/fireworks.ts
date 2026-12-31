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
/** 0 a ball of stars, 1 a willow whose gold hangs and falls, 2 a ring, 3 a ball that glitters as it dies, 4 a great
 *  ball of long pale-gold tails about a pink heart */
export type Kind = 0 | 1 | 2 | 3 | 4;
export interface Shell { x: number; y: number; z: number; age: number; r: number; life: number; rise: number; kind: Kind; seed: number; colour: readonly [number, number, number] }

const COLOURS = [[1, 0.2, 0.13], [1, 0.52, 0.14], [0.25, 1, 0.36], [0.2, 0.46, 1], [0.72, 0.28, 1], [1, 0.3, 0.6], [0.95, 0.92, 0.85]] as const, GOLD = [1, 0.62, 0.22] as const, PALE = [1, 0.8, 0.55] as const;
/** Seconds from one swell of the show to the next. */
export const SWELL = 36;
/** How busy the sky is at `t` seconds, 0 to 1: it builds, crowds at the end of each swell, and then is quiet for a breath. */
export const busy = (t: number) => { const k = (t % SWELL) / SWELL; return k < 0.9 ? 0.15 + 0.85 * (k / 0.9) ** 2 : 0; };
/** Seconds until the next shell. */
export const gap = (t: number, r: number) => (1.15 - 0.95 * busy(t)) * (0.6 + 0.8 * r);

export function shell(site: Site, rnd: () => number): Shell {
  const n = rnd(), kind: Kind = n < 0.32 ? 0 : n < 0.48 ? 1 : n < 0.58 ? 2 : n < 0.74 ? 3 : 4, r = (kind === 4 ? 105 : kind === 1 ? 85 : 60) + 60 * rnd(), up = (kind === 4 ? 190 : 130) + 130 * rnd();
  return { x: site.x + (rnd() - 0.5) * 90, y: site.y + up, z: site.z + (rnd() - 0.5) * 90, age: 0, r, life: kind === 1 ? 4.6 : kind === 4 ? 3.4 : 2.4 + rnd(), rise: Math.sqrt(up / CLIMB), kind, seed: rnd(), colour: kind === 1 ? GOLD : kind === 4 ? PALE : COLOURS[Math.floor(rnd() * COLOURS.length)] };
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

/** Where the curtain's strands leave the deck: every 3 m along both its edges, in runs of ten with a gap between, as the racks
 *  are hung. The fourth number is how far from the crown each is, 0 to 1. Even entries are on the left edge, odd on the right. */
export function curtain(b: Bridge): [number, number, number, number][] {
  const out: [number, number, number, number][] = [], n = Math.floor(b.span / 2 / 3.2);
  for (let i = -n; i <= n; i++) { if ((i + n) % 13 > 9) continue; for (const side of [-0.5, 0.5]) out.push([...along(b, i * 3.2, side * (b.width + 1), b.deck - 1), Math.abs(i) / n]); }
  return out;
}
/** Where comets go up from: along the arch between the fountains, and three from the head of each pylon. The fourth number is how
 *  far from the crown each is, 0 to 1, and for the pylons 2, or -2 at the end the bearing comes from. */
export function comets(b: Bridge): [number, number, number, number][] {
  const out: [number, number, number, number][] = [];
  for (let i = -11; i <= 11; i++) { const s = ((i + 0.5) / 12) * b.span * 0.4; out.push([...along(b, s, (i % 2 ? 0.5 : -0.5) * b.gap, b.crown - b.fall * (s / (b.span / 2)) ** 2 + 1), Math.min(1, Math.abs(i) / 11)]); }
  if (b.pylons) for (const e of [-1, 1]) for (const side of [-0.5, 0.5]) for (let i = 0; i < 3; i++) out.push([...along(b, e * b.pylons.from, side * b.pylons.gap, b.pylons.top + 1), e * 2]);
  return out;
}
/** Sparks to a strand, and pieces to a comet's tail. */
const SPARKS = 26, TAIL = 16;
/** Puffs of smoke over the arch. */
const PUFFS = 30;
// The curtain pours as long as the show lasts, unrolling from the middle outward. A strand's sparks all take one path, so they
// draw a line: out from the deck, bending down, white-hot at the top, gold below, and dead before the water.
const CURTAIN_VERT = /* glsl */ `attribute vec4 spot; attribute float n; uniform float uT,uEnd,uPx,uLevel; uniform vec2 uAlong; varying vec2 vU; varying vec3 vC; varying float vFlash;
float h(float n){ return fract(sin(n*12.9898)*43758.5453); }
vec3 at(float t,float s,float side){ vec2 o=vec2(-uAlong.y,uAlong.x)*side*(9.+5.*h(s+.3))+uAlong*(1.5+2.*h(s+.6)); float e=1.-exp(-t*1.1); return vec3(o.x*e*1.6,-4.*t-7.*t*t/(1.+.22*t),o.y*e*1.6); }
void main(){ vU=position.xy*2.; vC=vec3(0.); vFlash=0.; gl_Position=vec4(2.,2.,2.,1.);
  float s=floor(n/${SPARKS}.), side=mod(s,2.)*2.-1., life=2.1+.7*h(s), c=uT/life+fract(n/${SPARKS}.)+h(n)*.03, k=fract(c), t=k*life, born=uT-t, id=n+floor(c)*.173; if(born<spot.w*3.5||born>uEnd) return;
  float sput=.55+.45*h(s+floor(born*5.)); vec3 j=vec3(h(id+.5)-.5,0.,h(id+.9)-.5)*1.6*k, p=spot.xyz+at(t,s,side)+j, q=spot.xyz+at(max(t-.13,0.),s,side)+j; if(p.y<uLevel) return;
  float D=distance(cameraPosition,p), px=uPx*D, wide=.42, W=max(wide,px*.7), L=length(p-q); vec3 a=L>1e-3?(p-q)/L:vec3(0.,-1.,0.), z=(cameraPosition-p)/D, x=normalize(cross(a,z));
  float flare=step(.9,h(floor(uT*9.+h(id)*9.)+id)); vec3 col=mix(vec3(1.,.90,.66),vec3(1.,.55,.26),smoothstep(.1,.75,k)); col=mix(col,vec3(1.,.22,.2),smoothstep(.75,1.,k));
  vC=col*(2.*sput+2.4*flare)*smoothstep(0.,.03,k)*pow(1.-k,.6)*sqrt(wide/W); gl_Position=projectionMatrix*viewMatrix*vec4(mix(q,p,position.y+.5)+a*position.y*2.*W+x*position.x*2.*W,1.); }`;
// Three volleys while the fountains are out: red-headed comets off the arch, leaning each way so that they cross, and fans of
// three from the pylons, leaning out over the approaches. Seven tenths of a comet's length is the tail it leaves hanging.
const COMET_VERT = /* glsl */ `attribute vec4 spot; attribute float n; uniform float uT,uEnd,uPx,uLevel; uniform vec2 uAlong; varying vec2 vU; varying vec3 vC; varying float vFlash;
float h(float n){ return fract(sin(n*12.9898)*43758.5453); }
void main(){ vU=position.xy*2.; vC=vec3(0.); vFlash=0.; gl_Position=vec4(2.,2.,2.,1.);
  float s=floor(n/${TAIL}.), i=mod(n,${TAIL}.), local=mod(uT,12.)-7.2-min(abs(spot.w),1.)*.7, v=clamp(floor(local/1.35),0.,2.), age=local-v*1.35; if(age<0.||age>1.55||uT-age>uEnd) return;
  bool pylon=abs(spot.w)>1.5; float lean=pylon?sign(spot.w)*(.22+.2*mod(s,3.)):(mod(s+v,2.)*2.-1.)*(.3+.3*h(s+v*7.)), t=age-i*.045; if(t<0.) return;
  vec3 d=normalize(vec3(uAlong.x*lean,1.,uAlong.y*lean)); float sp=pylon?92.:74.+22.*h(s+v*3.); float t1=min(t,1.05), t0=max(t1-.05,0.);
  vec3 p=spot.xyz+d*sp*t1*(1.-.22*t1)-vec3(0.,9.*t1*t1,0.), q=spot.xyz+d*sp*t0*(1.-.22*t0)-vec3(0.,9.*t0*t0,0.); if(t>1.05&&i>0.) return;
  vec3 w=vec3(sin(i*1.7+s),0.,cos(i*2.1+s))*i*.06; p+=w; q+=w; if(p.y<uLevel) return; float k=i/${TAIL}., D=distance(cameraPosition,p), px=uPx*D, out_=1.-smoothstep(.95,1.5,age); vec3 z=(cameraPosition-p)/D;
  if(i<.5){ // the head's red light about it
    vec3 X=normalize(cross(vec3(0.,1.,0.),z)), Y=cross(z,X); vFlash=1.; vC=vec3(1.,.10,.20)*1.5*out_; gl_Position=projectionMatrix*viewMatrix*vec4(p+(X*position.x+Y*position.y)*2.*max(9.,px*4.),1.); return; }
  float wide=mix(1.,.55,k), W=max(wide,px*.75), L=length(p-q); vec3 a=L>1e-3?(p-q)/L:d, x=normalize(cross(a,z));
  vC=mix(vec3(1.,.86,.72),vec3(1.,.28,.32),smoothstep(.1,.7,k))*2.6*pow(1.-k,1.3)*out_*sqrt(wide/W); gl_Position=projectionMatrix*viewMatrix*vec4(mix(q,p,position.y+.5)+a*position.y*2.*W+x*position.x*2.*W,1.); }`;
// Smoke, seen only by the light in it: pink from the comets, ember from the fountains, thickening over the first half minute.
const SMOKE_VERT = /* glsl */ `attribute vec4 spot; attribute float n; uniform float uT,uLit,uPx; uniform vec2 uWind; varying vec2 vU; varying vec3 vC; varying float vFlash;
float h(float n){ return fract(sin(n*12.9898)*43758.5453); }
void main(){ vU=position.xy*2.; vFlash=1.; float life=13.+6.*h(n), c=uT/life+h(n+.3), k=fract(c), id=n+floor(c)*.173, m=mod(uT,12.);
  vec3 p=spot.xyz+vec3(uWind.x,0.,uWind.y)*k*42.+vec3((h(id+.1)-.5)*50.,4.+k*46.,(h(id+.7)-.5)*50.), z=normalize(cameraPosition-p), X=normalize(cross(vec3(0.,1.,0.),z)), Y=cross(z,X);
  float comet=smoothstep(7.2,8.4,m)*(1.-smoothstep(11.2,12.,m)); vec3 col=mix(vec3(.75,.20,.10),vec3(1.,.10,.22),.35+.65*comet); vC=col*(.055+.10*comet)*sin(k*3.1416)*uLit*min(1.,uT/20.)*step(uT-k*life,uT);
  gl_Position=projectionMatrix*viewMatrix*vec4(p+(X*position.x+Y*position.y)*2.*mix(26.,58.,k),1.); }`;

/** Tongues of flame to a fountain. */
const TONGUES = 64;
// Fountains burn for seven seconds in twelve, lit from the crown outward. A tongue belongs to the moment it left the nozzle, so
// one already in the air finishes its flight when the fountain is cut off.
const FLAME_VERT = /* glsl */ `attribute vec4 spot; attribute float n; uniform float uT,uEnd,uPx,uLevel; varying vec2 vU; varying vec3 vC; varying float vFlash;
float h(float n){ return fract(sin(n*12.9898)*43758.5453); }
void main(){ vU=position.xy*2.; vC=vec3(0.); vFlash=0.; gl_Position=vec4(2.,2.,2.,1.);
  float life=1.05+.5*h(n), c=uT/life+h(n+.31), k=fract(c), t=k*life, born=uT-t, id=n+floor(c)*.173; if(born<0.||born>uEnd||mod(born+12.-spot.w*1.4,12.)>7.) return;
  vec3 d=normalize(vec3(h(id+.5)-.5,2.6,h(id+.9)-.5)); float v=(44.+16.*h(id+.77));
  vec3 p=spot.xyz+d*v*t-vec3(0.,14.*t*t,0.), vel=d*v-vec3(0.,28.*t,0.), a=normalize(vel), z=normalize(cameraPosition-p), x=normalize(cross(a,z)); if(p.y<uLevel) return;
  float px=uPx*distance(cameraPosition,p), true_=mix(.9,3.4,sqrt(k)), W=max(true_,px*.75), L=W+mix(5.,2.5,k);
  vec3 col=mix(mix(vec3(1.,.86,.5),vec3(1.,.42,.08),smoothstep(0.,.35,k)),vec3(.75,.09,.02),smoothstep(.4,1.,k)); vC=col*1.15*pow(1.-k,1.2)*(true_/W);
  gl_Position=projectionMatrix*viewMatrix*vec4(p+a*position.y*2.*L+x*position.x*2.*W,1.); }`;
const SIGN_VERT = /* glsl */ `attribute vec3 spot; attribute float n; uniform float uT,uLit,uPx,uLevel; varying vec2 vU; varying vec3 vC; varying float vFlash;
void main(){ vU=position.xy*2.; vFlash=1.; vC=vec3(0.); gl_Position=vec4(2.,2.,2.,1.); if(spot.y<uLevel) return; vec3 z=normalize(cameraPosition-spot), x=normalize(cross(vec3(0.,1.,0.),z)), y=cross(z,x); float W=max(1.5,uPx*distance(cameraPosition,spot)*1.6);
  vC=vec3(1.,.93,.78)*3.4*uLit*(.9+.1*sin(uT*2.+n*.4)); gl_Position=projectionMatrix*viewMatrix*vec4(spot+(x*position.x+y*position.y)*2.*W,1.); }`;

const VERT = /* glsl */ `
#define STARS ${STARS}
uniform vec4 uP[${SHELLS}],uQ[${SHELLS}],uC[${SHELLS}]; uniform float uPx,uLevel,uFogDen,uFocusDist,uHaze; varying vec2 vU; varying vec3 vC; varying float vFlash;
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
    bool heart=kind==4&&h(id+.55)<.3; if(kind==4){ fall=5.5; trail=heart?.2:.95; if(heart) r*=.42; else if(n>105) return; }
    a=P.xyz+at(d,r,fall,t); b=P.xyz+at(d,r,fall,t-trail); float k=t/(Q.y*(.75+.25*h(id+.13)));
    if(k>1.) return; lum=pow(1.-k,1.4)*(kind==1?2.2:kind==4?2.6:3.2);
    col=mix(vec3(1.,.95,.85),col,smoothstep(0.,.12,k)); if(kind==1) col=mix(col,vec3(1.,.3,.07),k*.7); if(heart) col=vec3(1.,.16,.34); if(kind==0&&h(Q.w*71.)>.6) col=mix(col,col.brg,smoothstep(.35,.5,k));
    if(kind==3){ float g=smoothstep(.35,.55,k); col=mix(col,vec3(1.,.9,.7),g); lum*=mix(1.,3.*step(.62,h(floor(t*11.+h(id)*11.)+id)),g); }
  }
  if(a.y<uLevel) return;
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
  on = false; show: Show; private shells: THREE.Mesh; private bridge: { flames: THREE.Mesh; curtain: THREE.Mesh; comets: THREE.Mesh; smoke: THREE.Mesh; sign: THREE.Mesh } | null = null;
  private u = { uP: { value: [] as THREE.Vector4[] }, uQ: { value: [] as THREE.Vector4[] }, uC: { value: [] as THREE.Vector4[] } };
  /** the bridge's: seconds since the fountains were lit, when they were cut off, and how far the sign is lit, 0 to 1 */
  private b = { uT: { value: 0 }, uEnd: { value: -1 }, uLit: { value: 0 }, uPx: U.uPx, uLevel: U.uLevel, uWind: U.uWind, /** the way the bridge runs, in x and z */ uAlong: { value: new THREE.Vector2(0, -1) } };
  constructor(en: Engine, sites: Site[], bridge?: Bridge) {
    this.show = new Show(sites); for (const a of Object.values(this.u)) for (let i = 0; i < SHELLS; i++) a.value.push(new THREE.Vector4(0, 0, 0, -1));
    this.shells = lights(en, SHELLS * STARS, VERT, { uPx: U.uPx, uLevel: U.uLevel, uFogDen: U.uFogDen, uFocusDist: U.uFocusDist, uHaze: U.uHaze, ...this.u }); if (!bridge) return;
    const a = (bridge.bearing * Math.PI) / 180; this.b.uAlong.value.set(Math.sin(a), -Math.cos(a)); if (bridge.pylons) U.uGala.value.set(Math.cos(a), Math.sin(a), Math.cos(a) * toX(bridge.lon) + Math.sin(a) * toZ(bridge.lat), 0);
    const piece = (at: number[][], each: number, shader: string) => { const P = at.flatMap((p) => Array.from({ length: each }, () => p)); return lights(en, P.length, shader, this.b, { spot: [new Float32Array(P.flat()), at[0].length], n: [Float32Array.from(P, (_, i) => i), 1] }); };
    const F = fountains(bridge); this.bridge = { flames: piece(F, TONGUES, FLAME_VERT), curtain: piece(curtain(bridge), SPARKS, CURTAIN_VERT), comets: piece(comets(bridge), TAIL, COMET_VERT), smoke: piece(Array.from({ length: PUFFS }, (_, i) => F[(i * 7) % F.length]), 1, SMOKE_VERT), sign: piece(sign(bridge), 1, SIGN_VERT) };
  }
  /** whether anything is still to be seen */ get alive() { return this.on || this.show.alive || !!(this.bridge?.curtain.visible || this.bridge?.sign.visible); }
  update(dt: number) {
    if (this.on) this.show.start(); else this.show.on = false; this.show.step(dt); if (this.bridge) this.dress(dt, this.bridge); if (!(this.shells.visible = this.show.alive)) return;
    const { uP, uQ, uC } = this.u; this.show.air.forEach((s, i) => { if (!s) { uP.value[i].w = -1; return; } uP.value[i].set(s.x, s.y, s.z, s.age); uQ.value[i].set(s.r, s.life, s.kind, s.seed); uC.value[i].set(...s.colour, s.rise); });
  }
  /** What is on the bridge, lit with the show; the last sparks finish, and the sign and the smoke fade, when it stops. */
  private dress(dt: number, { flames, curtain, comets, smoke, sign }: NonNullable<Fireworks['bridge']>) {
    const b = this.b; if (this.on && !curtain.visible) b.uT.value = 0; b.uT.value += dt; if (this.on) b.uEnd.value = b.uT.value;
    b.uLit.value = Math.min(1, Math.max(0, b.uLit.value + (this.on ? dt / 2 : -dt / 1.2))); U.uGala.value.w = b.uLit.value; smoke.visible = sign.visible = b.uLit.value > 0; flames.visible = comets.visible = this.on || b.uT.value - b.uEnd.value < 2; curtain.visible = this.on || b.uT.value - b.uEnd.value < 3.4;
  }
}
