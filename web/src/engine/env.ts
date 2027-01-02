import * as THREE from 'three';
import { flag } from './flags.ts';

/** Uniforms shared by reference across every material in the city. */
const v3 = (x = 0, y = 0, z = 0) => ({ value: new THREE.Vector3(x, y, z) });
const f = (v = 0) => ({ value: v });
export const U = {
  uSunDir: v3(0.4, 0.7, 0.3), uSunCol: v3(2.6, 2.4, 2.1), uSkyCol: v3(0.5, 0.6, 0.75), uGndCol: v3(0.3, 0.28, 0.25),
  uHorizon: v3(0.8, 0.85, 0.9), uZenith: v3(0.3, 0.5, 0.8), uFogCol: v3(0.8, 0.85, 0.9), uFogDen: f(0.00002), uHaze: f(0), uFocusDist: f(5000),
  uNight: f(0), uLamps: f(0), uTime: f(0), uHour: f(12), uWet: f(0), uSnow: f(0), uLeaf: f(1), uAutumn: f(0), uSpring: f(0), uGrass: f(1),
  uShadowMap: { value: null as THREE.Texture | null }, uShadowMat: { value: new THREE.Matrix4() }, uShadowOn: f(1), uShadowTexel: f(1 / 4096), uShadowWorld: f(1),
  uNoise: { value: null as THREE.Texture | null }, uHeight: { value: null as THREE.Texture | null }, uHeightBox: { value: new THREE.Vector4(0, 0, 1, 1) },
  /** pictures worn by flat faces of hand-built landmarks (pictures.ts): the sheet, and where each is */ uPicture: { value: null as THREE.Texture | null }, uPictureAt: { value: null as THREE.Texture | null },
  uCloudOff: { value: new THREE.Vector2() }, uCloud: f(0.2), uWind: { value: new THREE.Vector2(1, 0) }, uTide: f(0), /** the sea's surface: the tide, and any rise over it (flood.ts) */ uLevel: f(0), uWave: f(0.4),
  /** the Harbour Bridge's pylons (span.ts), and the fireworks' lighting of them (fireworks.ts): the direction to the bridge's right in x and z, how far along it the bridge's middle is, and how far those on the far side have gone red, 0 to 1 */ uGala: { value: new THREE.Vector4(1, 0, 0, 0) },
  uRefl: f(0), uReflOn: f(0), uReflTex: { value: null as THREE.Texture | null }, uRes: { value: new THREE.Vector2(1, 1) }, uTraffic: f(0.5), uTrafficOn: f(1), /** 1 while cars near the camera are models (cars.ts), and so not painted */ uCarNear: f(0), uXray: f(0), uPx: f(0.001), uMoonDir: v3(-0.4, 0.5, 0.2), uMoon: f(0), uFlash: f(0), uPlain: f(0), /** 1 for a city whose painted models' points are finer than the rest (tools/bake/fine.py; meta.json) */ uFine: f(0),
  /** the volumetric deck's cloud map (clouds/clouds.ts): R sunlight through it at sea level, G cover above; its footprint (x0, z0, width, depth) */
  /** a building looked at by itself (focus.ts): how far all others have sunk, 0 to 1; the one kept, by its box and by what (its chance byte; 0 that, 1 any hand-built piece, 2 anything) */
  uLone: f(0), uKeepBox: { value: new THREE.Vector4() }, uKeepBy: { value: new THREE.Vector2() },
  /** the eye it is seen from, its outline of eight sides on the screen, and (how far the trees before it have shrunk, its distance, the picture's width over its height, half-heights to a metre one metre off) */
  uAimView: { value: new THREE.Matrix4() }, uAimLo: { value: new THREE.Vector4() }, uAimHi: { value: new THREE.Vector4() }, uAim: { value: new THREE.Vector4(0, 0, 1, 1) }, /** its outline on the map */ uPlanLo: { value: new THREE.Vector4() }, uPlanHi: { value: new THREE.Vector4() },
  uCloudTile: { value: null as THREE.Texture | null }, uShadowTaps: f(7),
  uCloudMap: { value: null as THREE.Texture | null }, uCloudMapOn: f(0), uCloudMapBox: { value: new THREE.Vector4(0, 0, 1, 1) },
};

/** The light a headlamp lays on the road: a wedge, `t` metres ahead of it and `x` to its side, starting `w` wide each way. */
export const BEAM = /* glsl */ `float beam(float t,float x,float w){ float h=w+max(t,0.)*.24; return step(0.,t)*(1.-smoothstep(h*.6,h,abs(x)))*(1.-smoothstep(4.,17.,t))/(1.+max(t,0.)*.05); }
`;
/** What the car models (cars.ts) and the painted cars (ground.ts) share, set from car-look.json: their colours, how solid the
 *  painted ones are, half the length of a car and of a truck, and where models give way to paint: metres a drawn pixel covers, at
 *  which the change starts and at which it is done. */
export const CAR_U = { uCarTone: v3(), uCarGlass: v3(), uCarPaint: f(0.65), uCarHalf: { value: new THREE.Vector2(2.2, 4.6) }, uCarFade: { value: new THREE.Vector2(0.55, 0.75) } };

export const FAR_MASK = /* glsl */ `
// true where a 4 km far tile must give way to a loaded 1 km tile. Integer maths, because floating-point powers of two are not exact on every GPU.
// What hangs over the far tile's edge (a building stands whole in the tile its middle is in) goes with the nearest 1 km tile inside it.
bool farMasked(vec2 L,float mask){ vec2 c=clamp(floor((vec2(L.x,-L.y)+2000.)/1000.),0.,3.); int b=int(c.y)*4+int(c.x); return ((int(mask+.5)>>b)&1)==1; }
`;
/** Options that change the picture (docs/performance/P-pixels.md), each compiled into every lit shader. */
const SHADOW_TAPS = Math.round(flag<number>('shadowTaps', 7, 'reads of the shadow map a fragment: 7, 4, 1 (the hardware’s own 2x2 filter alone), or 0 for the tier’s own number (high 7, medium and low 4, mini 1)'));
const SHADOW_IGN = flag<boolean>('shadowIgn', false, 'shadow filter turned by a fixed pattern of pixels and no sine or cosine, in place of a random angle');
export const CLOUD_TILE = flag<boolean>('cloudTile', false, 'the clouds’ shadow read once from a texture drawn at the start, in place of three reads of noise');
export const COMMON_FRAG = /* glsl */ `
#define SHADOW_TAPS ${SHADOW_TAPS}
#define SHADOW_IGN ${SHADOW_IGN ? 1 : 0}
#define CLOUD_TILE ${CLOUD_TILE ? 1 : 0}
precision highp float; precision highp sampler2D; precision highp sampler2DShadow;
uniform vec3 uSunDir,uSunCol,uSkyCol,uGndCol,uHorizon,uZenith,uFogCol,uMoonDir;
uniform float uFogDen,uHaze,uFocusDist,uNight,uLamps,uTime,uHour,uWet,uSnow,uLeaf,uAutumn,uSpring,uGrass,uShadowOn,uShadowTexel,uShadowWorld,uCloud,uXray,uPx,uMoon,uFlash,uPlain,uTraffic,uTrafficOn,uCarNear,uTide,uLevel,uWave,uRefl,uReflOn;
uniform vec2 uCloudOff,uWind; uniform vec4 uHeightBox,uCloudMapBox; uniform float uCloudMapOn; uniform sampler2D uCloudMap;
#if SHADOW_TAPS==0
uniform float uShadowTaps;
#endif
#if CLOUD_TILE==1
uniform sampler2D uCloudTile;
#endif
uniform sampler2DShadow uShadowMap; uniform sampler2D uNoise,uHeight; uniform mat4 uShadowMat;
${FAR_MASK}// the mirrored pass for water reflections keeps only what stands above the water
#define REFLCLIP if(uRefl>.5&&vW.y<uLevel+.05) discard;
float h11(float p){p=fract(p*.1031);p*=p+33.33;p*=p+p;return fract(p);}
float h21(vec2 p){vec3 q=fract(vec3(p.xyx)*.1031);q+=dot(q,q.yzx+33.33);return fract((q.x+q.y)*q.z);}
vec3 h33(vec3 p){p=fract(p*vec3(.1031,.1030,.0973));p+=dot(p,p.yxz+33.33);return fract((p.xxy+p.yxx)*p.zyx);}
float noise(vec2 p){return texture(uNoise,p).r;}
#define SHADOW_SUM(n) for(int i=0;i<n;i++){float t=(float(i)+.5)/float(n);vec2 o=R*(vec2(cos(float(i)*2.4),sin(float(i)*2.4))*sqrt(t)*2.1);r+=texture(uShadowMap,vec3(s.xy+o*uShadowTexel,s.z));}
float shadowAt(vec3 wp, vec3 N){
  if(uShadowOn<.5) return 1.;
  float ndl=clamp(dot(N,uSunDir),0.,1.);
  vec3 p=wp+N*uShadowWorld*(1.4-ndl)*1.6;
  vec4 c=uShadowMat*vec4(p,1.); vec3 s=c.xyz/c.w*.5+.5;
  if(s.z>1.||s.x<0.||s.x>1.||s.y<0.||s.y>1.) return 1.;
  float e=min(min(s.x,1.-s.x),min(s.y,1.-s.y)); float fade=smoothstep(0.,.06,e);
  s.z-=.0006;
#if SHADOW_TAPS==1
  return mix(1.,texture(uShadowMap,s),fade);
#else
#if SHADOW_TAPS==0
  if(uShadowTaps<1.5) return mix(1.,texture(uShadowMap,s),fade);
#endif
#if SHADOW_IGN==1
  // the angle in turns by interleaved gradient noise, and its sine and cosine as parabolas, within 6% of the true ones
  vec2 q=fract(fract(52.9829189*fract(dot(gl_FragCoord.xy,vec2(.06711056,.00583715))))+vec2(.75,.5))*2.-1.; q*=4.-4.*abs(q); mat2 R=mat2(q.x,q.y,-q.y,q.x);
#else
  float a=h21(gl_FragCoord.xy)*6.283; mat2 R=mat2(cos(a),sin(a),-sin(a),cos(a));
#endif
  float r=0.;
#if SHADOW_TAPS==0
  if(uShadowTaps<5.){ SHADOW_SUM(4) return mix(1.,r/4.,fade); }
  SHADOW_SUM(7) return mix(1.,r/7.,fade);
#else
  SHADOW_SUM(SHADOW_TAPS) return mix(1.,r/float(SHADOW_TAPS),fade);
#endif
#endif
}
float cloudAt(vec2 xz){
  vec2 p=xz*.000055+uCloudOff; float n=noise(p)*.62+noise(p*2.7+.3)*.26+noise(p*7.1+.7)*.12;
  return smoothstep(.74-uCloud*.5,.98-uCloud*.42,n+.06);
}
// with the volumetric deck on, its cloud map; beyond the map's edge, open sky. Overcast is left to sky.ts, which greys the light.
vec2 cloudMapUV(vec2 xz){ return (xz-uCloudMapBox.xy)/uCloudMapBox.zw; }
float cloudMapEdge(vec2 uv){ vec2 e=min(uv,1.-uv); return smoothstep(0.,.04,min(e.x,e.y)); }
float cloudCover(vec2 xz){ if(uCloudMapOn>.5){ vec2 uv=cloudMapUV(xz); return texture(uCloudMap,uv).g*cloudMapEdge(uv); } return cloudAt(xz); }
float cloudShadow(vec3 wp){
  if(uCloudMapOn>.5){ vec2 uv=cloudMapUV(wp.xz-uSunDir.xz*(max(wp.y,0.)/max(uSunDir.y,.05))); float T=texture(uCloudMap,uv).r;
    return 1.-.85*(1.-T)*cloudMapEdge(uv)*(1.-smoothstep(.85,1.,uCloud)); }
#if CLOUD_TILE==1
  vec2 at=wp.xz-uSunDir.xz/max(uSunDir.y,.25)*1400.; float c=smoothstep(.74-uCloud*.5,.98-uCloud*.42,texture(uCloudTile,(at*.000055+uCloudOff)*.1).r+.06);
#else
  float c=cloudAt(wp.xz-uSunDir.xz/max(uSunDir.y,.25)*1400.);
#endif
  return 1.-.5*c*smoothstep(0.,.15,uCloud)*(1.-smoothstep(.8,1.,uCloud)); }
vec3 sky(vec3 d){ float h=max(d.y,0.); vec3 c=mix(uHorizon,uZenith,1.-exp(-h*3.6)); float s=max(dot(d,uSunDir),0.); c+=uSunCol*(pow(s,350.)*1.2+pow(s,9.)*.055)*(1.-uCloud*.85); return c; }
vec3 lit(vec3 alb, vec3 N, vec3 wp, float ao){
  float ndl=max(dot(N,uSunDir),0.); float sh=ndl>0.?shadowAt(wp,N)*cloudShadow(wp):0.;
  vec3 amb=mix(uGndCol,uSkyCol,N.y*.5+.5);
  vec3 moon=vec3(.10,.14,.24)*uMoon*max(dot(N,uMoonDir),0.);
  return alb*(uSunCol*ndl*sh+(amb+moon)*ao+uFlash*vec3(1.6,1.7,2.1));
}
vec3 fog(vec3 c, vec3 wp, vec3 cam){
  float d=distance(wp,cam), k=1./(1.+uFocusDist/7000.); float x=max(0.,d-uFocusDist*.8);
  float f=1.-exp(-x*uFogDen*(.25+.75*k)); f=max(f,uHaze*(1.-exp(-d/uFocusDist*1.1))*(.35+.65*k)); f*=mix(1.,exp(-max(wp.y,0.)*.0016),.6);
  // the land ends in a straight line on the west, north and south, so there it goes into the fog, over some 5 km as seen from 9 km off or more. Nearer,
  // the band narrows with the distance, or it would cover the towns inside it.
  vec4 b=uHeightBox; float s=clamp(d/9000.,.04,1.), e=min((wp.x-b.x)/s-700.,min((wp.z-b.y)/s-1200.,(b.y+b.w-wp.z)/s-1700.)); e-=(noise(wp.xz*.00017)-.5)*2600.; f=max(f,1.-smoothstep(-200.,3000.,e)); float east=b.x+b.z-wp.x; f=max(f,1.-smoothstep(-30000.,3000.,east));
  return mix(c,uFogCol,clamp(f,0.,1.));
}
vec3 terrainN(vec2 xz,float k){
  vec2 uv=(xz-uHeightBox.xy)/uHeightBox.zw, e=1./vec2(textureSize(uHeight,0));
  float l=texture(uHeight,uv-vec2(e.x,0.)).r,r=texture(uHeight,uv+vec2(e.x,0.)).r,d=texture(uHeight,uv-vec2(0.,e.y)).r,t=texture(uHeight,uv+vec2(0.,e.y)).r;
  return normalize(vec3((l-r)*k,62.5,(d-t)*k));
}
`;
export const COMMON_VERT = /* glsl */ `precision highp float; uniform float uTime,uTide;`;

/**
 * The clouds' pattern before their cover is applied, once and for all in one tile. cloudAt() reads the noise at 1, 2.7 and 7.1
 * times a place that drifts with the wind, so its pattern repeats every ten of its units (182 km): drift moves where the tile is
 * read, and cover is a threshold on what is read, so neither draws it again. A texel is 89 m; detail finer than two is averaged.
 */
export function makeCloudTile(r: THREE.WebGLRenderer, n = 2048): THREE.WebGLRenderTarget {
  const rt = new THREE.WebGLRenderTarget(n, n, { format: THREE.RedFormat, depthBuffer: false, wrapS: THREE.RepeatWrapping, wrapT: THREE.RepeatWrapping, minFilter: THREE.LinearMipmapLinearFilter, magFilter: THREE.LinearFilter, generateMipmaps: true });
  const m = new THREE.ShaderMaterial({ uniforms: { uNoise: U.uNoise }, depthTest: false, depthWrite: false, vertexShader: 'varying vec2 p; void main(){ p=uv*10.; gl_Position=vec4(position.xy,0.,1.); }', fragmentShader: 'uniform sampler2D uNoise; varying vec2 p; void main(){ gl_FragColor=vec4(texture2D(uNoise,p).r*.62+texture2D(uNoise,p*2.7+.3).r*.26+texture2D(uNoise,p*7.1+.7).r*.12); }' });
  const q = new THREE.Mesh(new THREE.PlaneGeometry(2, 2), m), s = new THREE.Scene(); q.frustumCulled = false; s.add(q); r.setRenderTarget(rt); r.render(s, new THREE.OrthographicCamera(-1, 1, 1, -1, 0, 1)); r.setRenderTarget(null); q.geometry.dispose(); m.dispose(); return rt;
}

/** Tileable value-noise texture: cheap clouds, water and surface variation. */
export function makeNoise(n = 256): THREE.DataTexture {
  const d = new Uint8Array(n * n), oct = [8, 16, 32, 64], acc = new Float32Array(n * n);
  let seed = 1337; const rnd = () => ((seed = (seed * 16807) % 2147483647) / 2147483647);
  oct.forEach((k, o) => {
    const g = Float32Array.from({ length: k * k }, rnd), amp = 0.5 ** o;
    for (let y = 0; y < n; y++) for (let x = 0; x < n; x++) {
      const fx = (x / n) * k, fy = (y / n) * k, ix = Math.floor(fx), iy = Math.floor(fy);
      let u = fx - ix, v = fy - iy; u = u * u * (3 - 2 * u); v = v * v * (3 - 2 * v);
      const G = (a: number, b: number) => g[((b % k) * k) + (a % k)];
      acc[y * n + x] += amp * ((G(ix, iy) * (1 - u) + G(ix + 1, iy) * u) * (1 - v) + (G(ix, iy + 1) * (1 - u) + G(ix + 1, iy + 1) * u) * v);
    }
  });
  let lo = Infinity, hi = -Infinity; for (const a of acc) { lo = Math.min(lo, a); hi = Math.max(hi, a); }
  for (let i = 0; i < acc.length; i++) d[i] = ((acc[i] - lo) / (hi - lo)) * 255;
  const t = new THREE.DataTexture(d, n, n, THREE.RedFormat); t.wrapS = t.wrapT = THREE.RepeatWrapping;
  t.minFilter = THREE.LinearMipmapLinearFilter; t.magFilter = THREE.LinearFilter; t.generateMipmaps = true; t.anisotropy = 8; t.needsUpdate = true;
  return t;
}
