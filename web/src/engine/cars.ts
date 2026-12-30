/** The simulated street cars, as models, near the camera. They are pale and see-through, so that a solid vehicle in its livery
 *  is a real one and these are plainly not. They are the cars the ground shader paints (car-plan.ts), and where they stand it
 *  paints none (CAR_U): further out, where a car is a few pixels long, the painted ones take over. How they look, and
 *  their meshes, are car-look.json's; open the page with ?cars to change them (ui/car-fit.ts). */
import * as THREE from 'three';
import { CAR_U, COMMON_FRAG, COMMON_VERT, U } from './env.ts';
import { F, HALF, besideLive, placeCars, type Live, type PlacedCar } from './car-plan.ts';
import { MOST, carMesh, halfOf, parseLook, sideOf, wideOf, type Body, type CarLook } from './car-look.ts';
import saved from './car-look.json';
import type { Engine } from './engine.ts';

/** The look in car-look.json. */
export const SAVED: CarLook = parseLook(saved);
/** the models' own uniforms: uEdge is how much more solid, how bright and how sharp a car's edges are */
const V = { uWheel: { value: new THREE.Vector3() }, uSolid: { value: 0 }, uEdge: { value: new THREE.Vector3() }, uGlow: { value: 0 }, uLine: { value: 0 }, uSize: { value: 1 }, uShade: { value: 0 }, uLampK: { value: 1 }, uHide: { value: 0 } }, UNI = { ...U, ...CAR_U, ...V };

/* `a`: where, and how much of it to draw; `b`: which way it faces, and half its length */
const PLACE = `attribute vec4 a,b; uniform float uSize; invariant gl_Position;
vec3 up,side; void axes(){ side=normalize(cross(b.xyz,vec3(0.,1.,0.))); up=cross(side,b.xyz); }`;
const VERT = COMMON_VERT + `${PLACE} attribute float part; attribute vec2 rim; varying vec2 vE; varying vec3 vW,vN; varying float vPart,vA;
void main(){ axes(); vec3 q=position*uSize, w=a.xyz+side*q.x+up*q.y-b.xyz*q.z; vW=w; vN=side*normal.x+up*normal.y-b.xyz*normal.z; vPart=part; vE=rim; vA=a.w; gl_Position=projectionMatrix*viewMatrix*vec4(w,1.); }`;
const FRAG = COMMON_FRAG + /* glsl */ `varying vec3 vW,vN; varying float vPart,vA; varying vec2 vE; uniform float uLine; uniform vec3 uCarTone,uCarGlass,uWheel,uEdge; uniform float uSolid,uGlow,uLampK,uHide;
void main(){
  ${'' /* a lamp seen from behind is seen through the car */}
  if(uHide>.5&&vPart>2.5&&!gl_FrontFacing) discard;
  vec3 N=normalize(vN)*(gl_FrontFacing?1.:-1.), V=normalize(cameraPosition-vW); int p=int(vPart+.5); float edge=pow(1.-max(dot(N,V),0.),uEdge.z);
  vec3 alb=p==1?uCarGlass:p==2?uWheel:uCarTone; vec3 c=lit(alb,N,vW,1.);
  c+=uSkyCol*edge*uEdge.y+alb*(uLamps*.10+uGlow);
  ${'' /* lines about a pixel and a half wide, gone where a face is only a few pixels across */}
  vec2 w=max(fwidth(vE),1e-5), t=min(vE,1.-vE)/w; float line=uLine*(1.-smoothstep(.8,1.9,min(t.x,t.y)))*(1.-smoothstep(.12,.35,max(w.x,w.y))); c=mix(c,lit(vec3(.95),vec3(0.,1.,0.),vW,1.)+.25*uLamps,line);
  float lamp=0.; if(p==3){ c+=vec3(1.,.95,.82)*(uLamps*4.+.15)*uLampK; lamp=.3; } else if(p==4){ c+=vec3(1.,.06,.03)*(uLamps*2.4+.1)*uLampK; lamp=.3; }
  c=mix(c,c*.32+vec3(.012,.018,.026),uXray);
  gl_FragColor=vec4(fog(c,vW,cameraPosition),vA*min(1.,uSolid+uEdge.x*edge+lamp*uLamps*uLampK+line));
}`;
/* on the road under a car: its shadow, faint, since a dark one seen through the car made it look solid; and what its lamps throw, as ground.ts paints them. Drawn toward the eye in depth alone, as the road's surface is */
const ROAD_VERT = COMMON_VERT + `${PLACE} varying vec3 vW,vEye; varying vec2 vO; varying float vL,vA;
void main(){ axes(); vL=b.w*uSize; vA=a.w; vec3 s=(cameraPosition-a.xyz)/uSize; vEye=vec3(dot(s,side),dot(s,up),-dot(s,b.xyz)); vO=vec2(position.x*(1.6*uSize+1.),mix(-vL-3.,vL+16.,position.y)); vec3 w=a.xyz+side*vO.x+b.xyz*vO.y; vW=w; gl_Position=projectionMatrix*viewMatrix*vec4(w,1.);
  vec3 e=cameraPosition-w; float d=max(length(e),1e-3); vec4 q=projectionMatrix*viewMatrix*vec4(w+e*(min(1.2,d*.5)/d),1.); gl_Position.z=q.z/q.w*gl_Position.w; }`;
const ROAD_FRAG = COMMON_FRAG + /* glsl */ `uniform float uWide,uSize,uShade,uLampK,uHide; uniform vec4 uFoot[${MOST.blocks}],uSide[${MOST.blocks}]; uniform vec2 uTop[${MOST.blocks}]; uniform int uBlocks; varying vec3 vW,vEye; varying vec2 vO; varying float vL,vA;
// how far the way from p along d runs inside the car's blocks, in metres of its own: each is what lies within six planes
void cut(float c,float k,inout vec2 r){ if(abs(k)<1e-5){ if(c<0.) r.y=-1.; } else if(k>0.) r.x=max(r.x,-c/k); else r.y=min(r.y,-c/k); }
float through(vec3 p,vec3 d){ float most=0.; for(int i=0;i<${MOST.blocks};i++){ if(i>=uBlocks) break; vec4 f=uFoot[i],e=uSide[i]; vec2 t=uTop[i]; float h=f.y-f.x,s=(p.y-f.x)/h,k=d.y/h; vec2 r=vec2(0.,1e4);
  cut(s,k,r); cut(1.-s,-k,r); cut(p.z-mix(f.z,t.x,s),d.z-(t.x-f.z)*k,r); cut(mix(f.w,t.y,s)-p.z,(t.y-f.w)*k-d.z,r); float w=e.x+e.y*p.y+e.z*p.z,g=e.y*d.y+e.z*d.z; cut(w-p.x,g-d.x,r); cut(w+p.x,g+d.x,r); most=max(most,r.y-r.x); } return most; }
void main(){
  float x=vO.x, o=vO.y, W=uWide*uSize, sh=(1.-smoothstep(vL-.2,vL+.7,abs(o+.3)))*(1.-smoothstep(W-.2,W+.7,abs(x-.2)))*uShade;
  float hl=exp(-pow(max(0.,o-vL)/7.,2.)-x*x*.5)*step(vL-.3,o), tl=exp(-pow((o+vL)/1.1,2.)-x*x*.9), gl=max(uLamps,uWet*.35);
  vec3 g=(vec3(1.,.92,.76)*hl*.8+vec3(1.,.06,.03)*tl*.9)*gl*uLampK*mix(1.,.32,uXray); if(uHide>.5&&g.r>.002){ vec3 p=vec3(x,0.,-o)/uSize; g*=1.-smoothstep(0.,.08,through(p,normalize(vEye-p))); } gl_FragColor=vec4(g*vA,sh*vA);
}`;

/** The cars of one shape: their depth first, so that a car's far side and the cars behind it do not show through it, then themselves. */
class Stream {
  n = 0; private cap = 256; private a!: THREE.InstancedBufferAttribute; private b!: THREE.InstancedBufferAttribute; private geo: THREE.InstancedBufferGeometry[]; meshes: THREE.Mesh[]; private wide = { value: 1 }; private foot = { value: Array.from({ length: MOST.blocks }, () => new THREE.Vector4()) }; private top = { value: Array.from({ length: MOST.blocks }, () => new THREE.Vector2()) }; private side = { value: Array.from({ length: MOST.blocks }, () => new THREE.Vector4()) }; private blocks = { value: 0 }; private made = '';
  constructor(group: THREE.Group) {
    const body = new THREE.InstancedBufferGeometry();
    const road = new THREE.InstancedBufferGeometry(); road.setAttribute('position', new THREE.Float32BufferAttribute([-1, 0, 0, 1, 0, 0, 1, 1, 0, -1, 1, 0], 3)); road.setIndex([0, 1, 2, 0, 2, 3]);
    this.geo = [road, body]; this.meshes = [new THREE.Mesh(road, new THREE.ShaderMaterial({ ...BLEND, blendSrc: THREE.OneFactor, side: THREE.DoubleSide, uniforms: { ...UNI, uWide: this.wide, uFoot: this.foot, uTop: this.top, uSide: this.side, uBlocks: this.blocks }, vertexShader: ROAD_VERT, fragmentShader: ROAD_FRAG })), new THREE.Mesh(body, DEPTH), new THREE.Mesh(body, BODY)]; this.room();
    // after the buses and all else that stands on the ground
    this.meshes.forEach((m, i) => { m.renderOrder = 11 + i; m.frustumCulled = false; m.matrixAutoUpdate = false; m.visible = false; group.add(m); });
  }
  shape(b: Body) {
    const was = JSON.stringify(b); if (was === this.made) return; this.made = was; const m = carMesh(b), g = this.geo[1]; g.setAttribute('position', new THREE.Float32BufferAttribute(m.p, 3)); g.setAttribute('normal', new THREE.Float32BufferAttribute(m.n, 3)); g.setAttribute('rim', new THREE.Float32BufferAttribute(m.e, 2)); g.setAttribute('part', new THREE.Float32BufferAttribute(m.k, 1)); this.wide.value = wideOf(b);
    this.blocks.value = b.blocks.length; b.blocks.forEach((q, i) => { this.foot.value[i].set(q.y0, q.y1, q.z0, q.z1); this.top.value[i].set(q.t0, q.t1); this.side.value[i].set(...sideOf(q), 0); });
    this.room(); // the places anew too: letting go of a geometry frees every buffer it uses, and the shadows use the same places
  }
  /** the nearest car drawn whole to a point, as the last frame placed it */
  nearest(x: number, z: number): THREE.Vector3 | null { let d = Infinity, at = -1; for (let i = 0; i < this.n; i++) { if (this.a.getW(i) < 0.95) continue; const q = Math.hypot(this.a.getX(i) - x, this.a.getZ(i) - z); if (q < d) { d = q; at = i; } } return at < 0 ? null : new THREE.Vector3(this.a.getX(at), this.a.getY(at), this.a.getZ(at)); }
  private room() {
    const mk = (old?: THREE.InstancedBufferAttribute) => { const v = new Float32Array(this.cap * 4); if (old) v.set(old.array as Float32Array); const t = new THREE.InstancedBufferAttribute(v, 4); t.setUsage(THREE.DynamicDrawUsage); return t; };
    this.a = mk(this.a); this.b = mk(this.b); for (const g of this.geo) { g.dispose(); g.setAttribute('a', this.a); g.setAttribute('b', this.b); }
  }
  add(x: number, y: number, z: number, c: PlacedCar, k: number) { if (this.n >= this.cap) { this.cap *= 2; this.room(); } const i = this.n++; this.a.setXYZW(i, x, y, z, k); this.b.setXYZW(i, c.dx, c.dy, c.dz, HALF[c.truck ? 1 : 0]); }
  flush() { for (const g of this.geo) g.instanceCount = this.n; for (const m of this.meshes) m.visible = this.n > 0 && !(m.material === DEPTH && BODY.side === THREE.DoubleSide); if (this.n) for (const t of [this.a, this.b]) { t.clearUpdateRanges(); t.addUpdateRange(0, this.n * 4); t.needsUpdate = true; } }
}
// blended, but in the opaque pass, in renderOrder with the rest of the city: three.js blends an opaque material only if told how (live/depth.ts)
const BLEND: THREE.ShaderMaterialParameters = { transparent: false, depthWrite: false, blending: THREE.CustomBlending, blendDst: THREE.OneMinusSrcAlphaFactor, blendSrcAlpha: THREE.OneFactor, blendDstAlpha: THREE.OneMinusSrcAlphaFactor };
const DEPTH = new THREE.ShaderMaterial({ colorWrite: false, uniforms: UNI, vertexShader: VERT, fragmentShader: 'void main(){}' });
const BODY = new THREE.ShaderMaterial({ ...BLEND, blendSrc: THREE.SrcAlphaFactor, uniforms: UNI, vertexShader: VERT, fragmentShader: FRAG });

export class Cars {
  /** off, and the ground shader paints every car, near and far */ on = true;
  /** cars drawn in the last frame */ count = 0;
  /** the time to stand the cars at, or null to let them drive */ hold: number | null = null;
  private group = new THREE.Group(); private car: Stream; private truck: Stream; private ball = new THREE.Sphere();
  constructor(private en: Engine) { this.car = new Stream(this.group); this.truck = new Stream(this.group); en.scene.add(this.group); this.apply(SAVED); }
  /** Draw them so from the next frame on. */
  apply({ look: l, car, truck }: CarLook) {
    const c = new THREE.Color(), set = (v: THREE.Vector3, hex: string) => { c.set(hex); v.set(c.r, c.g, c.b); }; set(CAR_U.uCarTone.value, l.tone); set(CAR_U.uCarGlass.value, l.glass); set(V.uWheel.value, l.wheel);
    // seen through both its sides, each is less solid, so that the two together are as solid as asked
    const each = (s: number) => (l.inside ? 1 - Math.sqrt(1 - Math.min(1, s)) : s); V.uSolid.value = each(l.solid); V.uEdge.value.set(l.edgeSolid, l.edgeGlow, 1 / l.edgeWidth); V.uGlow.value = l.glow; V.uLine.value = l.line; V.uSize.value = l.size; V.uShade.value = l.shadow; V.uLampK.value = l.lamps; V.uHide.value = l.hideLamps ? 1 : 0; CAR_U.uCarPaint.value = l.painted;
    BODY.side = l.inside ? THREE.DoubleSide : THREE.FrontSide; BODY.needsUpdate = true;
    HALF[0] = halfOf(car); HALF[1] = halfOf(truck); CAR_U.uCarHalf.value.set(HALF[0], HALF[1]); const px = (HALF[0] * 2) / l.far; CAR_U.uCarFade.value.set(px * 0.86, px * 1.18); this.car.shape(car); this.truck.shape(truck);
  }
  nearest(kind: 'car' | 'truck', x: number, z: number) { return this[kind].nearest(x, z); }
  /** After the city has chosen this frame's tiles. `live`: the vehicles on the roads that the cars make way for. */
  update(live: Live[]) {
    const on = this.on && U.uTrafficOn.value > 0.5; U.uCarNear.value = on ? 1 : 0; this.car.n = this.truck.n = 0;
    if (on) {
      const cam = this.en.rig.cam.position, fr = this.en.frustum, px = U.uPx.value, fade = CAR_U.uCarFade.value, reach = fade.y / px, near = fade.x / px, size = V.uSize.value, time = this.hold ?? U.uTime.value, s = this.ball;
      this.en.city.nearLanes((t, cx, cz) => {
        if (Math.hypot(cam.x - cx, cam.z - cz) - 720 > reach) return; const v = live.filter((q) => Math.abs(q.x - cx) < 560 && Math.abs(q.z - cz) < 560);
        for (let i = 0; i < t.l.length / F; i++) {
          const o = i * F; s.center.set(cx + t.l[o + 7], t.p[t.l[o] * 4 + 1], cz + t.l[o + 8]); s.radius = t.l[o + 9] + 20; if (s.center.distanceTo(cam) - s.radius > reach || !fr.intersectsSphere(s)) continue;
          placeCars(t, i, time, U.uTraffic.value, (c) => {
            const x = cx + c.x, z = cz + c.z, d = Math.min(1, Math.max(0, (Math.hypot(cam.x - x, cam.y - c.y, cam.z - z) - near) / (reach - near))); let k = c.k * (1 - d * d * (3 - 2 * d));
            for (const q of v) { if (k <= 0) break; k *= besideLive(q, x, z, HALF[c.truck ? 1 : 0] * size); } if (k > 0.01) (c.truck ? this.truck : this.car).add(x, c.y, z, c, k);
          });
        }
      });
    }
    this.count = this.car.n + this.truck.n; this.car.flush(); this.truck.flush();
  }
}
