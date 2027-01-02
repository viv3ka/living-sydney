import * as THREE from 'three';
import { flag } from './flags.ts';
import { COMMON_FRAG, COMMON_VERT, U } from './env.ts';
import { CITY } from '../../../shared/city.ts';
import { toX, toZ } from '../../../shared/geo.ts';

const SKIP = flag<boolean>('waterSkip', false, 'noise for foam and whitecaps not read where the water shows none');
const FAR = Math.max(0, Math.round(flag<number>('waterFar', 0, 'where a pixel covers this many metres of water or more, its waves are drawn from their longest swell alone; 0 for all of them everywhere')));
const FRAG = COMMON_FRAG + /* glsl */ `
#define WATER_SKIP ${SKIP ? 1 : 0}
#define WATER_FAR ${FAR}
varying vec3 vW; varying vec2 vL;
uniform float uMode,uMaskLo,uInland; uniform sampler2D uShore,uReflTex; uniform vec4 uShoreBox; uniform vec2 uRes;

// Surface slope from three drifting octaves of the shared noise.
vec2 slope(vec2 p,float t){
  const float e=1./256.; vec2 w=uWind, s=vec2(0.);
#if WATER_FAR>0
  // the two shorter octaves fade out before WATER_FAR and are not read beyond it; their gradients are taken outside the branch
  vec2 gx=dFdx(p), gy=dFdy(p); float near=1.-smoothstep(.7,1.,max(length(gx),length(gy))/float(WATER_FAR));
  if(near>0.){ vec2 a=p*.011+w*t*1.1, ax=gx*.011, ay=gy*.011, b=p*.027-w.yx*t*.7+.37, bx=gx*.027, by=gy*.027; float a0=textureGrad(uNoise,a,ax,ay).r, b0=textureGrad(uNoise,b,bx,by).r;
    s+=near*(vec2(textureGrad(uNoise,a+vec2(e,0.),ax,ay).r-a0,textureGrad(uNoise,a+vec2(0.,e),ax,ay).r-a0)*.9+vec2(textureGrad(uNoise,b+vec2(e,0.),bx,by).r-b0,textureGrad(uNoise,b+vec2(0.,e),bx,by).r-b0)*.6); }
#else
  vec2 a=p*.011+w*t*1.1;        float a0=noise(a); s+=vec2(noise(a+vec2(e,0.))-a0,noise(a+vec2(0.,e))-a0)*.9;
  vec2 b=p*.027-w.yx*t*.7+.37;  float b0=noise(b); s+=vec2(noise(b+vec2(e,0.))-b0,noise(b+vec2(0.,e))-b0)*.6;
#endif
  vec2 c=p*.0041+w*t*.5;        float c0=noise(c); s+=vec2(noise(c+vec2(e,0.))-c0,noise(c+vec2(0.,e))-c0)*1.4;
  return s*2.;
}
#ifdef RIVERS
uniform sampler2D uRiver; uniform vec4 uRiverBox;
// x how much the river's water this is, y metres from the line down its middle
vec2 riverAt(vec2 xz){ vec2 uv=(xz-uRiverBox.xy)/uRiverBox.zw; return any(lessThan(uv,vec2(0.)))||any(greaterThan(uv,vec2(1.)))?vec2(0.,255.):texture(uRiver,uv).rg*vec2(1.,255.); }
// one layer of stones, s metres across: x the stone's own number, y 0 at its rim to 1 inside
vec2 stones(vec2 p,float s){
  p/=s; vec2 c=floor(p), f=fract(p); float a=9., b=9., id=0.;
  for(int j=-1;j<=1;j++) for(int i=-1;i<=1;i++){ vec2 g=vec2(float(i),float(j)); float h=h21(c+g); vec2 o=g+.15+.7*vec2(h,fract(h*57.3))-f; float d=dot(o,o); if(d<a){ b=a; a=d; id=fract(h*91.7); } else b=min(b,d); }
  return vec2(id,smoothstep(.02,.3,sqrt(b)-sqrt(a)));
}
// The bed: gravel and stones in ochre, umber and grey, weed in the slack water. Each size of detail goes as it falls under a pixel.
vec3 riverBed(vec2 p,float px){
  float bar=noise(p*.0031), weed=noise(p*.0053+.41), grit=noise(p*.021+.17), mott=noise(p*.06+.7);
  vec3 c=mix(vec3(.040,.033,.022),vec3(.245,.172,.086),smoothstep(.25,.8,bar*.4+grit*.35+mott*.25));
  c=mix(c,vec3(.060,.068,.026),smoothstep(.5,.74,weed)*.65);
  float n1=smoothstep(2.2,.5,px), n2=smoothstep(.9,.2,px);
  if(n1>.01){ vec2 s=stones(p+5.*(grit-.5),2.7); vec3 k=s.x<.4?vec3(.150,.140,.115):s.x<.55?vec3(.340,.200,.070):s.x<.8?vec3(.080,.062,.036):vec3(.075,.085,.032); c=mix(c,k*(.55+.5*s.y),.5*n1*smoothstep(.3,.6,mott)); }
  if(n2>.01){ vec2 s=stones(p+2.*(mott-.5),.9); c*=mix(1.,(.5+1.*s.x)*(.7+.35*s.y),n2); }
  return c;
}
// Points of light a pixel or so across at any zoom, each on its own beat: cells of size e, a few of them lit.
float glints(vec2 p,float e,float some){
  p/=e; vec2 c=floor(p); float h=h21(c), tw=sin(uTime*(1.5+3.*fract(h*37.))+h*400.)*.5+.5; vec2 o=.3+.4*vec2(fract(h*71.3),fract(h*13.7));
  return step(1.-some,fract(h*7.13))*tw*tw*smoothstep(.34,.08,length(p-c-o));
}
#endif
void main(){
  if(uMode>1.5&&farMasked(vL,uMaskLo)) discard;
  // The sea is one sheet under the whole city. The bake keeps land 1.15 m above it but in a pit (cities/__init__.py, PITS), which is left dry
  if(uInland<.5&&uHeightBox.z>1.&&texture(uHeight,(vW.xz-uHeightBox.xy)/uHeightBox.zw).r<1.) discard;
  vec3 V=normalize(cameraPosition-vW); float dist=distance(cameraPosition,vW), px=max(length(dFdx(vW)),length(dFdy(vW)));
#ifdef RIVERS
  vec2 ra=riverAt(vW.xz); float rv=ra.x, deep=0.;
#else
  const float rv=0.;
#endif
  float calm=(uInland>.5?.55:1.)*(1.-.72*rv), /* a river lies stiller than the harbour, and mirrors better for it */ chop=mix(.5,1.7,uWave)*calm, fade=1./(1.+px*.09);
  vec2 sl=slope(vW.xz,uTime*.012)*chop*(.25+.75*fade)*1.7; vec3 N=normalize(vec3(-sl.x,1.,-sl.y));
  float sd=uInland>.5?.12:texture(uShore,(vW.xz-uShoreBox.xy)/uShoreBox.zw).r;

  // body: green-grey in the shallows, deepening to a cold Atlantic blue
  vec3 wc=mix(vec3(.100,.200,.205),vec3(.040,.118,.150),smoothstep(0.,.13,sd)); wc=mix(wc,vec3(.020,.066,.104),smoothstep(.2,1.,sd));
  wc*=.94+.12*noise(vW.xz*.0006+uCloudOff*.3);
  float sh=shadowAt(vW,vec3(0.,1.,0.)); sh=mix(1.,sh,clamp(dot(uSunCol,vec3(.333))*.75-.1,0.,1.))*cloudShadow(vW); /* tower shadows leave the water as the sun does */
  vec3 c=wc*(uSunCol*(.22+.5*max(uSunDir.y,0.))*(.35+.65*sh)+uSkyCol*1.05);
#ifdef RIVERS
  if(rv>.004){
    // clear water stained like tea: the bed seen through the ripples near the banks, lost in brown as it deepens to the middle
    float mid=deep=uInland>.5?smoothstep(20.,5.,ra.y):max(smoothstep(9.,38.,sd*1800.),smoothstep(36.,12.,ra.y)); /* the shore map is too coarse for the narrower tidal reaches */
    float pool=uInland>.5?smoothstep(.3,.75,noise(vW.xz*.0022+.63)*.65+noise(vW.xz*.0074)*.35):.6, dep=mix(.3,1.5,pool)+mid*(2.6+1.6*pool)+(uInland>.5?0.:4.), /* the tidal reach is dredged between walls: silt, no stones */ vy=max(V.y,.25);
    vec2 at=vW.xz-V.xz/vy*dep*.55+sl*min(dep,2.)*2.2*smoothstep(4.,.3,px);
    float path=dep*(1.+1./sqrt(1.-(1.-vy*vy)*.565)); vec3 thru=exp(-path*mix(vec3(.21,.29,.46),vec3(.36,.41,.56),mid));
    float w1=noise(at*.034+uWind*uTime*.013), w2=noise(at*.041-uWind.yx*uTime*.011+.3), net=pow(1.-abs(w1-w2),14.);
    vec3 sun=uSunCol*max(uSunDir.y,0.)*(.12+.88*sh);
    vec3 bed=riverBed(at,px)*thru*(sun*(.74+1.1*net*smoothstep(2.2,.4,px)+.24*smoothstep(.4,2.2,px))+uSkyCol*.8);
    vec3 tea=vec3(.094,.075,.036)*(1.-thru.g)*(sun*.5+uSkyCol);
    float rip=noise(vW.xz*vec2(.024,.075)+sl*.6+uWind*uTime*.016)*.6+noise(vW.xz*vec2(.075,.19)-uWind.yx*uTime*.021+.6)*.4; // the sky caught on the ripples' backs
    c=mix(c,bed+tea+uSkyCol*.13*(1.-mid)*(uInland>.5?1.:0.)*smoothstep(.42,.85,rip),rv);
  }
#endif

  // sky, then the city itself: the scene mirrored about the waterline, broken by the waves and drawn out toward the viewer
  float fr=.02+.98*pow(1.-max(dot(N,V),0.),5.); vec3 R=reflect(-V,N); R.y=abs(R.y);
  vec3 env=sky(R)*(.8+.2*sh); float k=clamp(fr*1.25+.06,0.,1.), mirrored=0.;
  float rk=uReflOn*step(abs(uLevel-uTide),.01)*(1.-smoothstep(2.5,5.,abs(vW.y-uTide))); vec3 tail=vec3(0.);
  if(rk>.01){
    vec2 q=gl_FragCoord.xy/uRes; q.y=1.-q.y; float amp=(.010+.022*uWave)*calm/(1.+dist*.00022); vec2 d0=sl*amp*7.; vec4 acc=vec4(0.);
    for(int i=0;i<3;i++){ float t=float(i)*.5-.5; acc+=texture(uReflTex,q+d0*(1.+t*.8)+vec2(0.,t*amp*(1.2+abs(sl.y)*14.))); }
    acc/=3.; float w=acc.a*rk; mirrored=w; env=mix(env,acc.rgb,w); k=mix(k,clamp(fr*1.6+.16+.14*uLamps,0.,1.),w);
    // Waves tilt toward the viewer and catch lights from far up the shore: each lamp and window becomes a broken column across the water.
    // Only true light sources carry; sunlit walls do not.
    float thr=.2+1.9*dot(uSunCol,vec3(.333)), len=(.09+.15*uWave)*calm*(1.-.55*smoothstep(.45,.95,V.y)), tw=0.;
    for(int i=1;i<=7;i++){ float f=float(i)/7., wt=exp(-f*2.4); vec4 s=texture(uReflTex,q+d0*(1.+f*2.)+vec2(sl.x*amp*9.*f,-f*f*len)); tail+=max(s.rgb-thr,0.)*s.a*wt; tw+=wt; }
    tail*=rk/tw*(.3+1.5*smoothstep(.34,.72,noise(vW.xz*.05+uWind*uTime*.02)+sl.y*3.));
  }
#ifdef RIVERS
  // Brown to blue is one long gradient set by the angle the river is seen at, never by its ripples: looked down on, the silt; looked along, the sky, as blue or grey and as bright as the weather has it.
  if(rv>.004){ float along=.03+.97*pow(1.-clamp(V.y,0.,1.),2.6); vec3 Rf=normalize(vec3(-V.x,V.y+.5,-V.z)); /* wavelets lean to the viewer, so they mirror the sky higher up, where it is bluest */ env+=(sky(Rf)-sky(R))*(.8+.2*sh)*(1.-mirrored)*.75*rv; k=mix(k,max(along,mirrored*min(along*1.2+.05,1.)),rv); }
#endif
  c=mix(c,env,k)+tail*1.9;

  // sun: a broad glint and a field of sparkle; moon: a soft path
  vec3 Hv=normalize(V+uSunDir); float nh=max(dot(N,Hv),0.), day=smoothstep(-.02,.1,uSunDir.y)*(1.-uCloud*.8)*sh;
#if WATER_FAR>0
  vec2 sx=dFdx(vW.xz)*.23, sy=dFdy(vW.xz)*.23; float spark=0.; if(px<float(WATER_FAR)) spark=smoothstep(.56,.9,textureGrad(uNoise,vW.xz*.23+uWind*uTime*.045,sx,sy).r)*fade*(1.-smoothstep(.7,1.,px/float(WATER_FAR)));
#else
  float spark=smoothstep(.56,.9,noise(vW.xz*.23+uWind*uTime*.045))*fade;
#endif
  c+=uSunCol*(pow(nh,mix(90.,420.,fade))*.5+pow(nh,700.)*spark*5.)*day*(1.-.94*rv);
#ifdef RIVERS
  if(rv>.004){
    // silver glitter: ripples far steeper than the slope above turn single points to the sun, thickest toward it and in the runs
    float e=max(sqrt(length(dFdx(vW))*length(dFdy(vW))),.05)*3., l=log2(e), f=fract(l), lobe=pow(nh,8.);
    float run=smoothstep(.45,.72,noise(vW.xz*vec2(.006,.011)+uWind*uTime*.002)*.5+noise(vW.xz*vec2(.024,.075)+sl*.6+uWind*uTime*.016)*.5), some=(.04+1.1*run)*lobe;
    float pt=mix(glints(vW.xz,pow(2.,floor(l)),some),glints(vW.xz+17.,pow(2.,floor(l)+1.),some),f);
    c+=mix(uSunCol,vec3(dot(uSunCol,vec3(.333))),.7)*(pt*1.5*smoothstep(7.,1.5,px)+some*.07)*(1.-.85*deep)*day*rv;
  }
#endif
  c+=vec3(.5,.6,.85)*uMoon*pow(max(dot(N,normalize(V+uMoonDir)),0.),160.)*.4;

#if WATER_SKIP==1
  // as below, with the noise read only where what it is multiplied by is not zero
  if(uInland<.5&&px<14.){
    vec2 wx=dFdx(vW.xz), wy=dFdy(vW.xz); float foam=0., cap=0.;
    if(sd<.035) foam=smoothstep(.035,0.,sd)*smoothstep(.42,.75,textureGrad(uNoise,vW.xz*.02+vec2(uTime*.01,sin(uTime*.4)*.02),wx*.02,wy*.02).r)*smoothstep(14.,2.,px);
    if(px<8.) cap=smoothstep(.80-uWave*.16,.94-uWave*.1,textureGrad(uNoise,vW.xz*.016+uWind*uTime*.006,wx*.016,wy*.016).r*.6+textureGrad(uNoise,vW.xz*.06-uWind*uTime*.02,wx*.06,wy*.06).r*.4)*smoothstep(8.,1.,px)*uWave;
    c+=(1.-rv)*(vec3(.8)*foam*.22+vec3(.75)*cap)*(uSunCol*.19+uSkyCol*.6);
  }
#else
  if(uInland<.5){
    float foam=smoothstep(.035,0.,sd)*smoothstep(.42,.75,noise(vW.xz*.02+vec2(uTime*.01,sin(uTime*.4)*.02)))*smoothstep(14.,2.,px);
    float cap=smoothstep(.80-uWave*.16,.94-uWave*.1,noise(vW.xz*.016+uWind*uTime*.006)*.6+noise(vW.xz*.06-uWind*uTime*.02)*.4)*smoothstep(8.,1.,px)*uWave;
    c+=(1.-rv)*(vec3(.8)*foam*.22+vec3(.75)*cap)*(uSunCol*.19+uSkyCol*.6);
  }
#endif
  if(uXray>.01) c=mix(c,c*.3+vec3(.008,.016,.026),uXray);
  gl_FragColor=vec4(fog(c,vW,cameraPosition),1.);
}`;
const VERT = COMMON_VERT + 'attribute vec4 pos4; varying vec3 vW; varying vec2 vL; void main(){ vec4 w=modelMatrix*vec4(pos4.xyz,1.); vW=w.xyz; vL=pos4.xz*2047.9375; gl_Position=projectionMatrix*viewMatrix*w; }';
export const shore = { uShore: { value: null as THREE.Texture | null }, uShoreBox: { value: new THREE.Vector4(0, 0, 1, 1) } };
/** Where the city's rivers run (CITY.rivers), worked out once into a texture: red 1 on the river, falling to 0 off it and at its
 *  mouth; green the metres to the line down its middle. */
function riverMask() {
  const rivers = CITY.rivers ?? []; if (!rivers.length) return null;
  const runs = rivers.map((r) => ({ ...r, p: r.line.map(([lon, lat]) => [toX(lon), toZ(lat)]) }));
  let x0 = Infinity, z0 = Infinity, x1 = -Infinity, z1 = -Infinity; for (const r of runs) for (const [x, z] of r.p) { x0 = Math.min(x0, x); x1 = Math.max(x1, x); z0 = Math.min(z0, z); z1 = Math.max(z1, z); }
  const pad = 400, m = (Math.max(x1 - x0, z1 - z0) + 2 * pad) / 3072; x0 -= pad; z0 -= pad;
  const w = Math.ceil((x1 + pad - x0) / m), h = Math.ceil((z1 + pad - z0) / m), d = new Uint8Array(w * h * 2), S = (a: number, b: number, v: number) => { const t = Math.min(Math.max((v - a) / (b - a), 0), 1); return t * t * (3 - 2 * t); };
  for (let i = 1; i < d.length; i += 2) d[i] = 255;
  for (const r of runs) {
    const W = r.widths, half = (s: number) => { const i = W.findIndex(([m]) => m > s); if (i < 1) return (i ? W[W.length - 1] : W[0])[1] / 2; const [a, wa] = W[i - 1], [b, wb] = W[i]; return (wa + ((wb - wa) * (s - a)) / (b - a)) / 2; };
    let run = 0; // it gives way over a further quarter of that where other water joins
    for (let i = 1; i < r.p.length; i++) {
      const [ax, az] = r.p[i - 1], [bx, bz] = r.p[i], ux = bx - ax, uz = bz - az, L = Math.hypot(ux, uz) || 1e-6, reach = Math.max(half(run), half(run + L)) * 1.25;
      const c0 = Math.max(0, Math.floor((Math.min(ax, bx) - reach - x0) / m)), c1 = Math.min(w - 1, Math.ceil((Math.max(ax, bx) + reach - x0) / m)), r0 = Math.max(0, Math.floor((Math.min(az, bz) - reach - z0) / m)), r1 = Math.min(h - 1, Math.ceil((Math.max(az, bz) + reach - z0) / m));
      for (let y = r0; y <= r1; y++) for (let x = c0; x <= c1; x++) {
        const px = x0 + (x + 0.5) * m - ax, pz = z0 + (y + 0.5) * m - az, along = (px * ux + pz * uz) / (L * L); if (along < 0 && i > 1) continue; // behind it is the last stretch's, whose place in the fade at the mouth is its own
        const t = Math.min(Math.max(along, 0), 1), q = Math.hypot(px - ux * t, pz - uz * t), hw = half(run + L * t); if (q >= hw * 1.25) continue;
        const o = (y * w + x) * 2; d[o] = Math.max(d[o], 255 * (1 - S(hw, hw * 1.25, q)) * (r.mouth ? S(0, r.mouth, run + L * t) : 1)); d[o + 1] = Math.min(d[o + 1], q);
      }
      run += L;
    }
  }
  const t = new THREE.DataTexture(d, w, h, THREE.RGFormat); t.minFilter = t.magFilter = THREE.LinearFilter; t.unpackAlignment = 1; t.needsUpdate = true;
  return { uRiver: { value: t }, uRiverBox: { value: new THREE.Vector4(x0, z0, w * m, h * m) } };
}
let river: ReturnType<typeof riverMask> | undefined;
export function waterMaterial(kind: 'sea' | 'inland' | 'far') {
  river ??= riverMask();
  const m = new THREE.ShaderMaterial({ defines: river ? { RIVERS: '' } : {}, uniforms: { ...U, ...shore, ...river, uInland: { value: kind === 'sea' ? 0 : 1 }, uMode: { value: kind === 'far' ? 2 : 0 }, uMaskLo: { value: 0 } }, vertexShader: VERT, fragmentShader: FRAG });
  if (kind === 'sea') { m.polygonOffset = true; m.polygonOffsetFactor = 2.5; m.polygonOffsetUnits = 16; } else m.side = THREE.DoubleSide;
  return m;
}
