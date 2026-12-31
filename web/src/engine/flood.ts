/**
 * The sea risen over the city, to be seen through (docs/FLOOD_PLAN.md). Loaded only when a page asks for it with ?sea.
 *
 * The city is drawn as it always is, but for the sea's own sheet, which is left out. Then this lays the water over that picture: for each
 * pixel it finds where the line of sight meets the sea's level and, from the picture's depth, how far under that level the thing seen
 * lies. So a tower fades floor by floor, and no shape is made for the water at any level. What is written over the city (marks, trails,
 * weather) is drawn afterwards, on top.
 */
import * as THREE from 'three';
import { COMMON_FRAG, U } from './env.ts';
import type { Engine } from './engine.ts';
import { MOST_RISE, parseFlood, type FloodLook, type Num } from './flood-look.ts';
import { dry, hollows, reach } from './reach.ts';
import { shore } from './water.ts';
import saved from './flood-look.json';

export const SAVED: FloodLook = parseFlood(saved);
/** What is drawn at this order or later is written over the city, not standing in it: trails 44, marks 58, weather 48 to 70. */
const OVER = 41;

const FRAG = COMMON_FRAG + /* glsl */ `
varying vec2 vUv; uniform highp sampler2D tD; uniform sampler2D tC,tDry,uReflTex,uShore; uniform vec4 uShoreBox; uniform mat4 uIP,uCW,uP; uniform vec3 uEye; uniform vec2 uRes; uniform float uMirrorOn;
uniform vec3 kShallow,kDeep; uniform float kclear,ksolid,kfilm,ktint,kdeepAt,kunder,klights,kcaustics,kbend,kmirror,kwaves,kwaveSize,kglint,kedge,kedgeWidth,kfoam,klines,kstep;
// what the picture shows at uv: xyz where it is, w how far off; the sky is very far off
vec4 seen(vec2 uv,out bool none){ float z=texture(tD,uv).r; none=z>=.999999; vec4 p=uIP*vec4(vec3(uv,z)*2.-1.,1.); p.xyz/=p.w; return vec4((uCW*vec4(p.xyz,1.)).xyz,length(p.xyz)); }
vec2 slope(vec2 p,float t,float px){
  const float e=1./256.; vec2 w=uWind, s=vec2(0.); p/=kwaveSize; px/=kwaveSize;
  vec2 a=p*.011+w*t*1.1; float a0=noise(a); s+=vec2(noise(a+vec2(e,0.))-a0,noise(a+vec2(0.,e))-a0)*.9*smoothstep(60.,8.,px);
  vec2 b=p*.027-w.yx*t*.7+.37; float b0=noise(b); s+=vec2(noise(b+vec2(e,0.))-b0,noise(b+vec2(0.,e))-b0)*.6*smoothstep(25.,3.,px);
  vec2 c=p*.0041+w*t*.5; float c0=noise(c); s+=vec2(noise(c+vec2(e,0.))-c0,noise(c+vec2(0.,e))-c0)*1.4*smoothstep(160.,20.,px);
  return s*2.*mix(.5,1.7,uWave)*kwaves; }
// the share of each colour of light left after m metres of water
vec3 left(float m){ return max(exp(-3./kclear*mix(vec3(1.),vec3(1.9,.85,.75),ktint)*m),vec3(1.-ksolid)); }
vec3 body(float d,float sh){ return mix(kShallow,kDeep,smoothstep(0.,1.,sqrt(clamp(d/kdeepAt,0.,1.))))*(uSunCol*(.22+.5*max(uSunDir.y,0.))*(.35+.65*sh)+uSkyCol*1.05)*.62; }
void main(){
  bool none; vec4 at=seen(vUv,none); vec4 cc=texture(tC,vUv); gl_FragDepth=texture(tD,vUv).r; gl_FragColor=vec4(cc.rgb,1.);
  vec4 q=uIP*vec4(vUv*2.-1.,1.,1.); vec3 D=normalize(mat3(uCW)*(q.xyz/q.w)); if(none) at=vec4(uEye+D*4e5,4e5);
  bool below=uEye.y<uLevel; float t=abs(D.y)<1e-5?1e6:(uLevel-uEye.y)/D.y; if(t<0.) t=1e6;
  if(below){
    // the eye is in the water: all it sees is behind the water between, as far as the surface where it looks up through that
    float m=min(at.w,t); vec3 T=left(m); gl_FragColor=vec4(cc.rgb*T+body(max(uLevel-uEye.y,0.)+max(-D.y,0.)*m,1.)*(1.-T),T.g); return; }
  if(t>=at.w||t>3.9e5) return;
  vec3 P=uEye+D*t; vec2 huv=(P.xz-uHeightBox.xy)/uHeightBox.zw; if(huv.x>0.&&huv.y>0.&&huv.x<1.&&huv.y<1.&&texture(tDry,huv).r>.5) return;
  vec3 V=-D; float px=uPx*t/max(V.y,.15), fade=1./(1.+px*.09); vec2 sl=slope(P.xz,uTime*.012,px)*(.25+.75*fade)*1.7; vec3 N=normalize(vec3(-sl.x,1.,-sl.y));
  float depth0=none?1e3:max(uLevel-at.y,0.);
  // the waves bend the sight of what is below: look a little aside there, unless what that finds stands above the water or nearer than it
  vec2 uv=vUv+sl*vec2(1.,V.y)*kbend*min(depth0,12.)*.8/(t*uPx*uRes); /* metres aside, as a share of the picture */ if(kbend>0.&&all(greaterThan(uv,vec2(0.)))&&all(lessThan(uv,vec2(1.)))){ bool n2; vec4 a2=seen(uv,n2); if(n2||(a2.y<uLevel&&a2.w>t)){ none=n2; at=a2; cc=texture(tC,uv); } }
  float depth=none?1e3:max(uLevel-at.y,0.), sh=mix(1.,shadowAt(P,vec3(0.,1.,0.)),clamp(dot(uSunCol,vec3(.333))*.75-.1,0.,1.))*cloudShadow(P);
  float bed0=none?1.:0.;
  // no floor of the harbour is mapped: a plain one stands in, 4 m under today's sea at the shore and falling to 22 m
  if(none&&t<2e5){ float bed=uLevel-uTide+mix(4.,22.,smoothstep(0.,.2,texture(uShore,(P.xz-uShoreBox.xy)/uShoreBox.zw).r)); depth=bed; none=false; at=vec4(P-V*bed/max(V.y,.2),t+bed); at.y=uLevel-bed; cc.rgb=mix(vec3(.17,.16,.11),vec3(.07,.085,.06),noise(at.xz*.004))*(uSunCol*max(uSunDir.y,0.)*.6+uSkyCol); }
  // open water has nothing in the picture's depth: its surface stands there, for the focus and what is drawn over it
  if(bed0>0.){ vec4 s=uP*vec4(normalize(q.xyz/q.w)*t,1.); gl_FragDepth=clamp(s.z/s.w*.5+.5,0.,1.); }
  // light goes down steeper than it is looked at, as in real water, so a low view does not turn the water solid
  float vy=sqrt(1.-(1.-V.y*V.y)*.565), m=depth/vy;
  vec3 c=cc.rgb*kunder; float dark=smoothstep(.15,.6,uLamps); c=mix(c,min(c,(uSkyCol+uSunCol*.2)*.5+.01),dark*(1.-klights));
  if(kcaustics>0.&&!none){ vec2 w=at.xz; float w1=noise(w*.034+uWind*uTime*.013), w2=noise(w*.041-uWind.yx*uTime*.011+.3); c*=1.+kcaustics*2.2*pow(1.-abs(w1-w2),14.)*smoothstep(-.02,.25,uSunDir.y)*(1.-uCloud*.8)*sh*exp(-depth*.09)*smoothstep(6.,1.,px)*smoothstep(.0,1.,depth); }
  vec3 T=left(m); T*=1.-kfilm*smoothstep(0.,.5,depth); if(none) T=vec3(0.);
  c=c*T+body(depth,sh)*(1.-T);
  if(klines>0.&&!none){ float g=at.y-uLevel, f=abs(fract(g/kstep-.5)-.5)*kstep, wd=max(fwidth(g),1e-3); float l=1.-smoothstep(wd*.6,wd*1.8,f); c=mix(c,(uSkyCol+uSunCol*.3)*.75,l*klines*.6*smoothstep(kstep*.8,kstep*.2,wd)); }
  // the sky, and the city above the water mirrored in it
  float fr=.02+.98*pow(1.-max(dot(N,V),0.),5.); vec3 R=reflect(-V,N); R.y=abs(R.y); vec3 env=sky(R)*(.8+.2*sh); float k=clamp(fr*1.25+.05,0.,1.), rk=uReflOn*uMirrorOn;
  if(rk>.01){ vec2 r=vec2(vUv.x,1.-vUv.y); float amp=(.010+.022*uWave)*kwaves/(1.+t*.00022); vec4 a=vec4(0.); for(int i=0;i<3;i++){ float j=float(i)*.5-.5; a+=texture(uReflTex,r+sl*amp*7.*(1.+j*.8)+vec2(0.,j*amp*(1.2+abs(sl.y)*14.))); } a/=3.; env=mix(env,a.rgb,a.a*rk); k=mix(k,clamp(fr*1.6+.12+.14*uLamps,0.,1.),a.a*rk); }
  k=clamp(k*kmirror,0.,1.); c=mix(c,env,k);
  vec3 H=normalize(V+uSunDir); float nh=max(dot(N,H),0.), day=smoothstep(-.02,.1,uSunDir.y)*(1.-uCloud*.8)*sh; float spark=smoothstep(.56,.9,noise(P.xz*.23/kwaveSize+uWind*uTime*.045))*fade;
  c+=uSunCol*(pow(nh,mix(90.,420.,fade))*.5+pow(nh,700.)*spark*5.)*day*kglint+vec3(.5,.6,.85)*uMoon*pow(max(dot(N,normalize(V+uMoonDir)),0.),160.)*.4*kglint;
  // where the water meets land and walls, by how little of it there is between its surface and what is behind
  if(!none){ float thin=min(depth,(at.w-t)*.7), n=noise(P.xz*.05+vec2(uTime*.01,sin(uTime*.4)*.02)), w=max(kedgeWidth,px*1.2); vec3 white=uSunCol*.19+uSkyCol*.6;
    c=mix(c,white,kedge*(1.-smoothstep(w*.4,w,thin))); c=mix(c,white,kfoam*(1.-smoothstep(0.,kedgeWidth*4.,thin))*smoothstep(.42,.7,n)*smoothstep(14.,2.,px)); }
  gl_FragColor=vec4(fog(c,P,uEye),dot(T,vec3(.333))*(1.-k));
}`;

export class Flood {
  /** metres above today's sea: where it is going, and where it is */ goal = 0; rise = 0;
  /** while true the sea is drawn as it is today, to compare */ off = false;
  look!: FloodLook; /** hollows dry at this level; null until they are known */ dryCells: number | null = null;
  private rt: THREE.WebGLRenderTarget | null = null; private mat: THREE.ShaderMaterial; private quad: THREE.Mesh; private scene = new THREE.Scene(); private cam = new THREE.OrthographicCamera(-1, 1, 1, -1, 0, 1);
  private R: Float32Array | null = null; private cells: Int32Array | null = null; private mask: Uint8Array<ArrayBuffer> | null = null; private maskAt = NaN; private maskT = 0;
  constructor(private en: Engine) {
    const own: Record<string, { value: any }> = { tC: { value: null }, tD: { value: null }, tDry: { value: new THREE.DataTexture(new Uint8Array(1), 1, 1, THREE.RedFormat) }, uIP: { value: new THREE.Matrix4() }, uCW: { value: new THREE.Matrix4() }, uP: { value: new THREE.Matrix4() }, uEye: { value: new THREE.Vector3() }, uMirrorOn: { value: 1 }, kShallow: { value: new THREE.Color() }, kDeep: { value: new THREE.Color() } };
    own.tDry.value.needsUpdate = true; for (const k of Object.keys(SAVED)) if (k !== 'shallow' && k !== 'deep') own['k' + k] = { value: 0 };
    this.mat = new THREE.ShaderMaterial({ uniforms: { ...U, ...shore, ...own }, vertexShader: 'varying vec2 vUv; void main(){ vUv=position.xy*.5+.5; gl_Position=vec4(position.xy,0.,1.); }', fragmentShader: FRAG, depthFunc: THREE.AlwaysDepth, depthTest: true, depthWrite: true, toneMapped: false });
    this.quad = new THREE.Mesh(new THREE.PlaneGeometry(2, 2), this.mat); this.quad.frustumCulled = false; this.scene.add(this.quad); this.apply(SAVED);
    void en.city.exact.then(() => setTimeout(() => this.survey(), 0));
  }
  get on() { return !this.off && this.rise > 0.02; }
  apply(l: FloodLook) { this.look = l; const u = this.mat.uniforms; u.kShallow.value.set(l.shallow); u.kDeep.value.set(l.deep); for (const k in l) if (k !== 'shallow' && k !== 'deep') u['k' + k].value = l[k as Num]; }
  /** Find what the sea cannot get to, once: a third of a second or so for a whole city. */
  private survey() {
    const c = this.en.city, { gw, gh } = c.meta, sea = c.seaCells(); if (!sea) return;
    this.R = reach(c.heightData, sea, gw, gh, MOST_RISE + 5); this.cells = hollows(c.heightData, this.R, MOST_RISE + 5); this.mask = new Uint8Array(gw * gh);
    const t = new THREE.DataTexture(this.mask, gw, gh, THREE.RedFormat); t.minFilter = t.magFilter = THREE.LinearFilter; t.unpackAlignment = 1; this.mat.uniforms.tDry.value.dispose(); this.mat.uniforms.tDry.value = t; this.maskAt = NaN;
  }
  /** The mask is laid north row first, as the ground's heights are for the shader (heights.ts). */
  private mark(level: number) {
    const { gw, gh } = this.en.city.meta, m = this.mask!; this.dryCells = dry(m, this.en.city.heightData, this.R!, this.cells!, level, gw, gh); this.maskAt = level;
    for (let a = 0, b = gh - 1, row = new Uint8Array(gw); a < b; a++, b--) { row.set(m.subarray(a * gw, (a + 1) * gw)); m.copyWithin(a * gw, b * gw, (b + 1) * gw); m.set(row, b * gw); }
    this.mat.uniforms.tDry.value.needsUpdate = true;
  }
  /** Each frame, before anything is drawn. The sea goes to a new level over a second or so. */
  update(dt: number, now: number) {
    const d = this.goal - this.rise; this.rise = Math.abs(d) < 0.01 ? this.goal : this.rise + d * (1 - Math.exp(-dt * 3.5));
    const on = this.on; U.uLevel.value = U.uTide.value + (on ? this.rise : 0); this.en.city.sea.visible = !on; if (!on) return; this.en.city.waterInView = true;
    // the tide's own slow rise and fall is no reason to look again
    if (this.mask && (Number.isNaN(this.maskAt) || Math.abs(this.maskAt - U.uLevel.value) > 0.05) && now - this.maskT > 150) { this.maskT = now; this.mark(U.uLevel.value); }
  }
  /** What is written over the city, found afresh each frame: such things come and go. */
  private over(scene: THREE.Scene): THREE.Object3D[] { const out: THREE.Object3D[] = [], go = (o: THREE.Object3D) => { if (!o.visible || o === this.en.city.group) return; if (o.renderOrder >= OVER && !(o as THREE.Group).isGroup) out.push(o); for (const c of o.children) go(c); }; go(scene); return out; }
  /** Draws the scene into `from` and the water over it into a target of its own, which is given back with its colour and depth. */
  draw(r: THREE.WebGLRenderer, scene: THREE.Scene, cam: THREE.PerspectiveCamera, from: THREE.WebGLRenderTarget): THREE.WebGLRenderTarget {
    if (this.rt?.width !== from.width || this.rt.height !== from.height) { this.rt?.dispose(); this.rt = new THREE.WebGLRenderTarget(from.width, from.height, { type: THREE.HalfFloatType, depthBuffer: true }); this.rt.depthTexture = new THREE.DepthTexture(from.width, from.height, THREE.UnsignedIntType); }
    const over = this.over(scene), was = over.map((o) => o.layers.mask), eye = cam.layers.mask;
    try {
      for (const o of over) o.layers.mask = 2; r.render(scene, cam);
      const u = this.mat.uniforms; u.tC.value = from.texture; u.tD.value = from.depthTexture; u.uIP.value.copy(cam.projectionMatrixInverse); u.uCW.value.copy(cam.matrixWorld); u.uP.value.copy(cam.projectionMatrix); u.uEye.value.setFromMatrixPosition(cam.matrixWorld);
      r.setRenderTarget(this.rt); r.clear(); r.render(this.scene, this.cam);
      if (over.length) { cam.layers.mask = 2; r.render(scene, cam); }
    } finally { cam.layers.mask = eye; over.forEach((o, i) => { o.layers.mask = was[i]; }); }
    return this.rt;
  }
  /** Metres of water over the ground at a place; 0 where it is dry. */
  depthAt(x: number, z: number): number {
    const c = this.en.city, m = c.meta, d = U.uLevel.value - c.height(x, z); if (d <= 0 || !this.on) return 0; if (!this.R) return d;
    const i = Math.round((x - m.gx0) / m.cell), j = Math.round((-z - m.gn0) / m.cell); return i < 0 || j < 0 || i >= m.gw || j >= m.gh || this.R[j * m.gw + i] > U.uLevel.value ? 0 : d;
  }
}
