/**
 * The Harbour Bridge by night: the lamps along its deck, lit whenever the city's are. Its steel and its pylons are lit in the buildings'
 * own shader (buildings.ts, tints 13 and 14). What the fireworks hang on the bridge (fireworks.ts) is placed and drawn with the same means.
 */
import * as THREE from 'three';
import { U } from './env.ts';
import type { Engine } from './engine.ts';
import { toX, toZ } from '../../../shared/geo.ts';
import type { City } from '../../../shared/city.ts';

export type Bridge = NonNullable<NonNullable<City['fireworks']>['bridge']>;
/** A point of the bridge in the city's frame: `s` metres along it from the crown, `t` across it (to the right of its bearing), `y` above the sea. */
export function along(b: Bridge, s: number, t: number, y: number): [number, number, number] {
  const a = (b.bearing * Math.PI) / 180, e = Math.sin(a), n = Math.cos(a); return [toX(b.lon) + e * s + n * t, y, toZ(b.lat) - n * s + e * t];
}
const FRAG = /* glsl */ `varying vec2 vU; varying vec3 vC; varying float vFlash;
void main(){ float e=vFlash>.5?pow(max(1.-length(vU),0.),2.):(1.-vU.x*vU.x)*smoothstep(-1.,.8,vU.y)*smoothstep(1.,.8,vU.y); gl_FragColor=vec4(vC*max(e,0.),max(e,0.)); }`;

/** Lamps: round and soft, never smaller than a pixel or so, and dark under a risen sea. */
export const SIGN_VERT = /* glsl */ `attribute vec3 spot; attribute float n; uniform float uT,uLit,uPx,uLevel; varying vec2 vU; varying vec3 vC; varying float vFlash;
void main(){ vU=position.xy*2.; vFlash=1.; vC=vec3(0.); gl_Position=vec4(2.,2.,2.,1.); if(spot.y<uLevel) return; vec3 z=normalize(cameraPosition-spot), x=normalize(cross(vec3(0.,1.,0.),z)), y=cross(z,x); float W=max(1.5,uPx*distance(cameraPosition,spot)*1.6);
  vC=vec3(1.,.93,.78)*3.4*uLit*(.9+.1*sin(uT*2.+n*.4)); gl_Position=projectionMatrix*viewMatrix*vec4(spot+(x*position.x+y*position.y)*2.*W,1.); }`;

/** A quad drawn `n` times, adding its light to what is behind it. */
export function lights(en: Engine, n: number, vertexShader: string, uniforms: Record<string, THREE.IUniform>, attrs: Record<string, [Float32Array, number]> = {}) {
  const q = new THREE.PlaneGeometry(1, 1), g = new THREE.InstancedBufferGeometry(); g.index = q.index; g.setAttribute('position', q.getAttribute('position')); g.instanceCount = n;
  for (const [k, [a, size]] of Object.entries(attrs)) g.setAttribute(k, new THREE.InstancedBufferAttribute(a, size));
  const m = new THREE.Mesh(g, new THREE.ShaderMaterial({ transparent: true, depthWrite: false, side: THREE.DoubleSide, blending: THREE.CustomBlending, blendSrc: THREE.OneFactor, blendDst: THREE.OneFactor, uniforms, vertexShader, fragmentShader: FRAG }));
  m.frustumCulled = false; m.renderOrder = 65; m.visible = false; m.userData.span = true; en.scene.add(m); en.glows.push(m); return m;
}

/** Where the deck's lamps stand: at each of the arch's 28 panels, along both edges. */
export function lamps(b: Bridge): [number, number, number][] { return Array.from({ length: 29 }, (_, i) => [-0.5, 0.5].map((side) => along(b, (i / 28 - 0.5) * b.span, side * (b.width + 1), b.deck + 1))).flat(); }

/** Hang the lamps; what comes back is called each frame. */
export function lightSpan(en: Engine, b: Bridge, up: () => boolean = () => true): () => void {
  const a = (b.bearing * Math.PI) / 180, G = U.uGala.value; G.set(Math.cos(a), Math.sin(a), Math.cos(a) * toX(b.lon) + Math.sin(a) * toZ(b.lat), G.w);
  const L = lamps(b), lit = { value: 0 }, m = lights(en, L.length, SIGN_VERT, { uT: { value: 0 }, uLit: lit, uPx: U.uPx, uLevel: U.uLevel }, { spot: [new Float32Array(L.flat()), 3], n: [Float32Array.from(L, (_, i) => i), 1] });
  return () => { lit.value = U.uLamps.value * 1.5; m.visible = lit.value > 0.02 && up(); };
}
