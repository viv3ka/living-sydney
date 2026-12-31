/** The simulated street cars, as models, near the camera. They are pale and see-through, so that a solid vehicle in its livery
 *  is a real one and these are plainly not. They are the cars the ground shader paints (car-plan.ts), and where they stand it
 *  paints none (CAR_U): further out, where a car is a few pixels long, the painted ones take over. How they look, and
 *  their meshes, are car-look.json's; open the page with ?cars to change them (ui/car-fit.ts). */
import * as THREE from 'three';
import { BEAM, CAR_U, COMMON_FRAG, COMMON_VERT, U } from './env.ts';
import { F, HALF, besideLive, placeCars, type Live, type PlacedCar } from './car-plan.ts';
import { MOST, carMesh, halfOf, lampsOf, parseLook, sideOf, wideOf, type Body, type CarLook } from './car-look.ts';
import saved from './car-look.json';
import type { Engine } from './engine.ts';

/** The look in car-look.json. */
export const SAVED: CarLook = parseLook(saved);
/** the models' own uniforms: uEdge is how much more solid, how bright and how sharp a car's edges are */
const V = { uWheel: { value: new THREE.Vector3() }, uSolid: { value: 0 }, uEdge: { value: new THREE.Vector3() }, uGlow: { value: 0 }, uLine: { value: 0 }, uSize: { value: 1 }, uShade: { value: 0 }, uLampK: { value: 1 }, uHide: { value: 0 } }, UNI = { ...U, ...CAR_U, ...V };

/* `a`: where, and how much of it to draw; `b`: which way it faces, and how far its brake lights are on */
const PLACE = `attribute vec4 a,b; uniform float uSize; invariant gl_Position;
vec3 up,side; void axes(){ side=normalize(cross(b.xyz,vec3(0.,1.,0.))); up=cross(side,b.xyz); }`;
const VERT = COMMON_VERT + `${PLACE} attribute float part; attribute vec2 rim; varying vec2 vE; varying vec3 vW,vN,vQ,vM; varying float vPart,vA,vStop;
void main(){ axes(); vStop=b.w; vQ=position; vM=normal; vec3 q=position*uSize, w=a.xyz+side*q.x+up*q.y-b.xyz*q.z; vW=w; vN=side*normal.x+up*normal.y-b.xyz*normal.z; vPart=part; vE=rim; vA=a.w; gl_Position=projectionMatrix*viewMatrix*vec4(w,1.); }`;
const FRAG = COMMON_FRAG + /* glsl */ `varying vec3 vW,vN,vQ,vM; varying float vPart,vA,vStop; varying vec2 vE; uniform vec3 uTail; uniform float uLine; uniform vec3 uCarTone,uCarGlass,uWheel,uEdge; uniform float uSolid,uGlow,uLampK,uHide;
void main(){
  ${'' /* a lamp seen from behind is seen through the car */}
  if(uHide>.5&&vPart>2.5&&!gl_FrontFacing) discard;
  vec3 N=normalize(vN)*(gl_FrontFacing?1.:-1.), V=normalize(cameraPosition-vW); int p=int(vPart+.5); float edge=pow(1.-max(dot(N,V),0.),uEdge.z);
  vec3 alb=p==1?uCarGlass:p==2?uWheel:p==4?mix(uCarTone,vec3(.30,.015,.012),max(uLamps,vStop)):uCarTone; vec3 c=lit(alb,N,vW,1.);
  c+=uSkyCol*edge*uEdge.y+alb*(uLamps*.10+uGlow);
  ${'' /* lines about a pixel and a half wide, gone where a face is only a few pixels across */}
  vec2 w=max(fwidth(vE),1e-5), t=min(vE,1.-vE)/w; float line=uLine*(1.-smoothstep(.8,1.9,min(t.x,t.y)))*(1.-smoothstep(.12,.35,max(w.x,w.y))); c=mix(c,lit(vec3(.95),vec3(0.,1.,0.),vW,1.)+.25*uLamps,line);
  float lamp=0.; if(p==3){ c+=vec3(1.,.95,.82)*(uLamps*4.+.15)*uLampK; lamp=.3; }
  ${'' /* a red reflector, which at night gives back a little of the light about it, and lights up only as the car slows */}
  else if(p==4){ c+=vec3(1.,.06,.03)*(uLamps*.32+vStop*(1.1+uLamps*2.2))*uLampK; lamp=.3; }
  ${'' /* what the brake lights cast on the panel about them, and faintly on what faces up beside them: uTail is where the right one is */}
  float red=0.; if(vStop>0.&&p<2){ vec3 n=normalize(vM), q=vQ-uTail, r=vQ-uTail*vec3(-1.,1.,1.); red=vStop*(max(n.z,0.)+.3*max(n.y,0.))*(1./(1.+dot(q,q)*5.)+1./(1.+dot(r,r)*5.))*smoothstep(-.9,-.1,q.z)*(.25+uLamps*.75)*uLampK; c=mix(c,c*vec3(.9,.16,.14),min(1.,red*1.5))+vec3(1.,.04,.02)*red*.9; }
  c=mix(c,c*.32+vec3(.012,.018,.026),uXray);
  gl_FragColor=vec4(fog(c,vW,cameraPosition),vA*min(1.,red*.6+uSolid+uEdge.x*edge+lamp*max(uLamps,p==4?vStop:0.)*uLampK+line));
}`;
/* on the road under a car: its shadow, faint, since a dark one seen through the car made it look solid; and what its lamps throw, as ground.ts paints them. Drawn toward the eye in depth alone, as the road's surface is */
const ROAD_VERT = COMMON_VERT + `${PLACE} uniform float uLong; varying vec3 vW,vEye; varying vec2 vO; varying float vL,vA,vStop;
void main(){ axes(); vL=uLong*uSize; vStop=b.w; vA=a.w; vec3 s=(cameraPosition-a.xyz)/uSize; vEye=vec3(dot(s,side),dot(s,up),-dot(s,b.xyz)); vO=vec2(position.x*(1.6*uSize+1.+position.y*4.5),mix(-vL-3.,vL+17.,position.y)); vec3 w=a.xyz+side*vO.x+b.xyz*vO.y; vW=w; gl_Position=projectionMatrix*viewMatrix*vec4(w,1.);
  vec3 e=cameraPosition-w; float d=max(length(e),1e-3); vec4 q=projectionMatrix*viewMatrix*vec4(w+e*(min(1.2,d*.5)/d),1.); gl_Position.z=q.z/q.w*gl_Position.w; }`;
const ROAD_FRAG = COMMON_FRAG + BEAM + /* glsl */ `uniform vec2 uHead; uniform float uWide,uSize,uShade,uLampK,uHide; uniform vec4 uFoot[${MOST.blocks}],uSide[${MOST.blocks}]; uniform vec3 uTop[${MOST.blocks}]; uniform int uBlocks,uAxles; uniform float uAxle[${MOST.axles}]; uniform vec2 uWheelAt; varying vec3 vW,vEye; varying vec2 vO; varying float vL,vA,vStop;
// how far the way from p along d runs inside the car's blocks, in metres of its own: each is what lies within six planes
void cut(float c,float k,inout vec2 r){ if(abs(k)<1e-5){ if(c<0.) r.y=-1.; } else if(k>0.) r.x=max(r.x,-c/k); else r.y=min(r.y,-c/k); }
float through(vec3 p,vec3 d){ float most=0.; for(int i=0;i<${MOST.blocks};i++){ if(i>=uBlocks) break; vec4 f=uFoot[i],e=uSide[i]; vec3 t=uTop[i]; float h=f.y-f.x,s=(p.y-f.x)/h,k=d.y/h,H=t.z-f.x,S=(p.y-f.x)/H,K=d.y/H,m=(t.z-f.y)/max(t.y-t.x,.01); vec2 r=vec2(0.,1e4);
  cut(s,k,r); cut(f.y+m*(p.z-t.x)-p.y,m*d.z-d.y,r); cut(p.z-mix(f.z,t.x,s),d.z-(t.x-f.z)*k,r); cut(mix(f.w,t.y,S)-p.z,(t.y-f.w)*K-d.z,r); float w=e.x+e.y*p.y+e.z*p.z,g=e.y*d.y+e.z*d.z; cut(w-p.x,g-d.x,r); cut(w+p.x,g+d.x,r); most=max(most,r.y-r.x); } return most; }
// whether a wheel stands in the way: each is an eight-sided disc, uWheelAt.x out from the middle and uWheelAt.y in radius
float wheel(vec3 p,vec3 d){ if(abs(d.x)<1e-4) return 0.; for(int s=0;s<2;s++){ float t=((s==0?1.:-1.)*uWheelAt.x-p.x)/d.x; if(t<=0.) continue; vec3 h=p+d*t;
  for(int i=0;i<${MOST.axles};i++){ if(i>=uAxles) break; vec2 q=abs(vec2(h.y-uWheelAt.y,h.z-uAxle[i])); if(max(max(q.x,q.y),(q.x+q.y)*.7071)<uWheelAt.y*.9239) return 1.; } } return 0.; }
void main(){
  float x=vO.x, o=vO.y, W=uWide*uSize, sh=(1.-smoothstep(vL-.2,vL+.7,abs(o+.3)))*(1.-smoothstep(W-.2,W+.7,abs(x-.2)))*uShade;
  ${'' /* a wedge from each headlamp (uHead: how far out it is, and how far ahead), brightest where the two cross */}
  float t=o-uHead.y*uSize, h1=beam(t,x-uHead.x*uSize,.3), h2=beam(t,x+uHead.x*uSize,.3), hl=max(h1,h2)+.35*min(h1,h2), tl=exp(-pow((o+vL)/1.1,2.)-x*x*.9)*vStop, k=max(uLamps,uWet*.35)*uLampK*mix(1.,.32,uXray);
  if(uHide>.5&&k*(hl+tl)>.002){ vec3 p=vec3(x,0.,-o)/uSize, d=normalize(vEye-p); k*=(1.-smoothstep(0.,.08,through(p,d)))*(1.-wheel(p,d)); }
  ${'' /* a headlamp lights what is on the road, so most of its light multiplies what is drawn there: an alpha below 0 does that, the picture being kept in floats. The rest is added, for roads no street lamp lights */}
  gl_FragColor=vec4((vec3(1.,.92,.76)*hl*.16+vec3(1.,.06,.03)*tl*.9)*k*vA,(sh-hl*k*1.6)*vA);
}`;

/** The cars of one shape: their depth first, so that a car's far side and the cars behind it do not show through it, then themselves. */
class Stream {
  n = 0; private cap = 256; private a!: THREE.InstancedBufferAttribute; private b!: THREE.InstancedBufferAttribute; private geo: THREE.InstancedBufferGeometry[]; meshes: THREE.Mesh[]; private wide = { value: 1 }; private long = { value: 1 }; private head = { value: new THREE.Vector2() }; private tail = { value: new THREE.Vector3() }; private body: THREE.ShaderMaterial; private axle = { value: new Float32Array(MOST.axles) }; private axles = { value: 0 }; private wheelAt = { value: new THREE.Vector2() }; private foot = { value: Array.from({ length: MOST.blocks }, () => new THREE.Vector4()) }; private top = { value: Array.from({ length: MOST.blocks }, () => new THREE.Vector3()) }; private side = { value: Array.from({ length: MOST.blocks }, () => new THREE.Vector4()) }; private blocks = { value: 0 }; private made = '';
  constructor(group: THREE.Group) {
    this.body = new THREE.ShaderMaterial({ ...BLEND, blendSrc: THREE.SrcAlphaFactor, uniforms: { ...UNI, uTail: this.tail }, vertexShader: VERT, fragmentShader: FRAG });
    const body = new THREE.InstancedBufferGeometry();
    const road = new THREE.InstancedBufferGeometry(); road.setAttribute('position', new THREE.Float32BufferAttribute([-1, 0, 0, 1, 0, 0, 1, 1, 0, -1, 1, 0], 3)); road.setIndex([0, 1, 2, 0, 2, 3]);
    this.geo = [road, body]; this.meshes = [new THREE.Mesh(road, new THREE.ShaderMaterial({ ...BLEND, blendSrc: THREE.OneFactor, side: THREE.DoubleSide, uniforms: { ...UNI, uWide: this.wide, uLong: this.long, uHead: this.head, uAxle: this.axle, uAxles: this.axles, uWheelAt: this.wheelAt, uFoot: this.foot, uTop: this.top, uSide: this.side, uBlocks: this.blocks }, vertexShader: ROAD_VERT, fragmentShader: ROAD_FRAG })), new THREE.Mesh(body, DEPTH), new THREE.Mesh(body, this.body)]; this.room();
    // after the buses and all else that stands on the ground
    this.meshes.forEach((m, i) => { m.renderOrder = 11 + i; m.frustumCulled = false; m.matrixAutoUpdate = false; m.visible = false; group.add(m); });
  }
  shape(b: Body) {
    const was = JSON.stringify(b); if (was === this.made) return; this.made = was; const m = carMesh(b), g = this.geo[1]; g.setAttribute('position', new THREE.Float32BufferAttribute(m.p, 3)); g.setAttribute('normal', new THREE.Float32BufferAttribute(m.n, 3)); g.setAttribute('rim', new THREE.Float32BufferAttribute(m.e, 2)); g.setAttribute('part', new THREE.Float32BufferAttribute(m.k, 1)); this.wide.value = wideOf(b); this.long.value = halfOf(b); const l = lampsOf(b); this.head.value.set(l?.front[0] ?? 0, l ? -l.front[1] : halfOf(b)); this.tail.value.set(l?.back[0] ?? 0, b.lamps.y, l?.back[1] ?? halfOf(b));
    this.axles.value = b.wheels.r > 0 ? b.wheels.z.length : 0; this.axle.value.set(b.wheels.z); this.wheelAt.value.set(b.wheels.x, b.wheels.r);
    this.blocks.value = b.blocks.length; b.blocks.forEach((q, i) => { this.foot.value[i].set(q.y0, q.y1, q.z0, q.z1); this.top.value[i].set(q.t0, q.t1, q.u1); this.side.value[i].set(...sideOf(q), 0); });
    this.room(); // the places anew too: letting go of a geometry frees every buffer it uses, and the shadows use the same places
  }
  /** whether a car's far side shows through it */
  inside(on: boolean) { this.body.side = on ? THREE.DoubleSide : THREE.FrontSide; this.body.needsUpdate = true; }
  /** the nearest car drawn whole to a point, as the last frame placed it */
  nearest(x: number, z: number): THREE.Vector3 | null { let d = Infinity, at = -1; for (let i = 0; i < this.n; i++) { if (this.a.getW(i) < 0.95) continue; const q = Math.hypot(this.a.getX(i) - x, this.a.getZ(i) - z); if (q < d) { d = q; at = i; } } return at < 0 ? null : new THREE.Vector3(this.a.getX(at), this.a.getY(at), this.a.getZ(at)); }
  private room() {
    const mk = (old?: THREE.InstancedBufferAttribute) => { const v = new Float32Array(this.cap * 4); if (old) v.set(old.array as Float32Array); const t = new THREE.InstancedBufferAttribute(v, 4); t.setUsage(THREE.DynamicDrawUsage); return t; };
    this.a = mk(this.a); this.b = mk(this.b); for (const g of this.geo) { g.dispose(); g.setAttribute('a', this.a); g.setAttribute('b', this.b); }
  }
  add(x: number, y: number, z: number, c: PlacedCar, k: number) { if (this.n >= this.cap) { this.cap *= 2; this.room(); } const i = this.n++; this.a.setXYZW(i, x, y, z, k); this.b.setXYZW(i, c.dx, c.dy, c.dz, c.brake); }
  flush() { for (const g of this.geo) g.instanceCount = this.n; for (const m of this.meshes) m.visible = this.n > 0 && !(m.material === DEPTH && this.body.side === THREE.DoubleSide); if (this.n) for (const t of [this.a, this.b]) { t.clearUpdateRanges(); t.addUpdateRange(0, this.n * 4); t.needsUpdate = true; } }
}
// blended, but in the opaque pass, in renderOrder with the rest of the city: three.js blends an opaque material only if told how (live/depth.ts)
const BLEND: THREE.ShaderMaterialParameters = { transparent: false, depthWrite: false, blending: THREE.CustomBlending, blendDst: THREE.OneMinusSrcAlphaFactor, blendSrcAlpha: THREE.OneFactor, blendDstAlpha: THREE.OneMinusSrcAlphaFactor };
const DEPTH = new THREE.ShaderMaterial({ colorWrite: false, uniforms: UNI, vertexShader: VERT, fragmentShader: 'void main(){}' });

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
    this.car.inside(l.inside); this.truck.inside(l.inside);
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
