import * as THREE from 'three';
import { COMMON_FRAG, COMMON_VERT, U } from './env.ts';
import { flag } from './flags.ts';
import { CITY, type PoolBasin, type PoolSite } from '../../../shared/city.ts';
import { toX, toZ } from '../../../shared/geo.ts';
import type { Engine } from './engine.ts';

/**
 * Pools and ocean baths drawn whole (CITY.pools). The bake paints a pool flat on the ground, and its 31 m ground grid runs a
 * cliff straight through most ocean baths. So round each site near the camera the ground is cut away (ground.ts asks onPad)
 * and drawn here instead. The pool's water is one flat quad: the shader follows the eye's ray through the surface, bends it,
 * and finds the floor or wall it meets, from the distance to the pool's edge kept in a texture.
 *
 * An ocean bath is a low kerb in a reef that the sea covers. The rock is a height field, most of it below the tide, that
 * climbs to the baked ground on the landward side and sinks out of sight to seaward, with no edge of its own. Over it lies a
 * moving sheet of sea: swell crosses it, breaks on the rock, and when tide and wave together stand above the kerb, runs on
 * into the pool. Farther off, the bake's painted pool stands in.
 */
const STAGED = flag('poolStaged', true, 'a pool built a few milliseconds a frame when the eye first comes near, not in one frame');
const SLOTS = 6, N = 320, NEAR = 4500, MAXB = 3, REACH = 44, SHEET = 170;
type P2 = [number, number];
/** four numbers a texel: metres to the water's edge (negative in it); to the edge of the ground cut away (negative within); the
 *  rock's height; and how open it lies to the swell, 0 to 1, or inside a pool the metres to its wall toward the sea (and there
 *  the third is which basin it is) */
const padTex = new THREE.DataArrayTexture(new Uint16Array(4 * N * N * SLOTS), N, N, SLOTS);
padTex.format = THREE.RGBAFormat; padTex.type = THREE.HalfFloatType; padTex.minFilter = padTex.magFilter = THREE.LinearFilter; padTex.generateMipmaps = false; padTex.unpackAlignment = 1; padTex.needsUpdate = true;
/** each slot's box: west and north edges, size, and the width of its deck */
export const padUniforms = { uPadTex: { value: padTex }, uPadBox: { value: Array.from({ length: SLOTS }, () => new THREE.Vector4(0, 0, 1, 0)) }, uPadN: { value: 0 },
  /** each slot's deck level: a bridge or pier (the ground's structures) higher than that is not cut */ uPadTop: { value: new Array(SLOTS).fill(0) } };
export const PAD_GLSL = /* glsl */ `
precision highp sampler2DArray; uniform sampler2DArray uPadTex; uniform vec4 uPadBox[${SLOTS}]; uniform int uPadN; uniform float uPadTop[${SLOTS}];
bool onPad(vec3 w,bool over){ vec2 p=w.xz; for(int i=0;i<${SLOTS};i++){ if(i>=uPadN) break; vec4 b=uPadBox[i]; vec2 q=(p-b.xy)/b.z; if(q.x>0.&&q.y>0.&&q.x<1.&&q.y<1.&&textureLod(uPadTex,vec3(q,float(i)),0.).g<0.&&!(over&&w.y>uPadTop[i]+.4)) return true; } return false; }
`;

const local = (r: [number, number][]): P2[] => r.map(([lon, lat]) => [toX(lon), toZ(lat)]);
/** Distance from a point to a ring's edge, negative inside it. */
export function ringDistance(r: P2[], x: number, z: number): number {
  let d = Infinity, inside = false;
  for (let i = 0, j = r.length - 1; i < r.length; j = i++) {
    const [ax, az] = r[j], [bx, bz] = r[i], ex = bx - ax, ez = bz - az, t = Math.min(1, Math.max(0, ((x - ax) * ex + (z - az) * ez) / (ex * ex + ez * ez || 1)));
    d = Math.min(d, Math.hypot(x - ax - ex * t, z - az - ez * t)); if (az > z !== bz > z && x < (ex * (z - az)) / ez + ax) inside = !inside;
  }
  return inside ? -d : d;
}
/** The smallest box round a ring: its middle, the direction of its long side, and half its length and width. */
export function ringBox(r: P2[]) {
  let best = { x: 0, z: 0, ux: 1, uz: 0, hl: 0, hw: 0 }, area = Infinity;
  for (let i = 0; i < r.length; i++) {
    const [ax, az] = r[i], [bx, bz] = r[(i + 1) % r.length], l = Math.hypot(bx - ax, bz - az); if (l < 0.5) continue; const ux = (bx - ax) / l, uz = (bz - az) / l;
    const us = r.map(([x, z]) => x * ux + z * uz), vs = r.map(([x, z]) => -x * uz + z * ux), u0 = Math.min(...us), u1 = Math.max(...us), v0 = Math.min(...vs), v1 = Math.max(...vs), a = (u1 - u0) * (v1 - v0); if (a >= area) continue; area = a;
    const cu = (u0 + u1) / 2, cv = (v0 + v1) / 2, x = cu * ux - cv * uz, z = cu * uz + cv * ux; best = u1 - u0 >= v1 - v0 ? { x, z, ux, uz, hl: (u1 - u0) / 2, hw: (v1 - v0) / 2 } : { x, z, ux: -uz, uz: ux, hl: (v1 - v0) / 2, hw: (u1 - u0) / 2 };
  }
  return best;
}

/** Smooth random numbers over the plane, 0 to 1, a cell a unit across. */
const rough = (x: number, z: number) => { const i = Math.floor(x), j = Math.floor(z), u = x - i, v = z - j, a = u * u * (3 - 2 * u), b = v * v * (3 - 2 * v), h = (p: number, q: number) => { const s = Math.sin(p * 127.1 + q * 311.7) * 43758.5453; return s - Math.floor(s); }; return (h(i, j) * (1 - a) + h(i + 1, j) * a) * (1 - b) + (h(i, j + 1) * (1 - a) + h(i + 1, j + 1) * a) * b; };
/** the 1 km ground tiles that a pool or its reef lies on */
export const POOL_TILES = new Set((CITY.pools ?? []).flatMap((p) => p.basins.flatMap((b) => local(b.ring).flatMap(([x, z]) => [-90, 90].flatMap((a) => [-90, 90].map((c) => `${Math.floor((x + a) / 1000)}_${Math.floor(-(z + c) / 1000)}`))))));
const STANDS = (CITY.pools ?? []).filter((p) => p.stand).map((p) => local(p.stand!));
/** Whether a stand built here stands on, or near, the 1 km tile about (cx, cz). */
export const standsIn = (cx: number, cz: number) => STANDS.some((r) => Math.abs(r[0][0] - cx) <= 700 && Math.abs(r[0][1] - cz) <= 700);
/** A building tile's triangles without those of a stand built here instead. The back wall is kept: the building behind shares it. */
export function withoutStands<T extends Uint16Array | Uint32Array>(p: Int16Array, idx: T, cx: number, cz: number): T {
  let out: T = idx;
  for (const r of STANDS) {
    if (Math.abs(r[0][0] - cx) > 700 || Math.abs(r[0][1] - cz) > 700) continue;
    const [f0, f1, b1, b0] = r, l = Math.hypot(f1[0] - f0[0], f1[1] - f0[1]), w = Math.hypot(b0[0] - f0[0], b0[1] - f0[1]), ux = (f1[0] - f0[0]) / l, uz = (f1[1] - f0[1]) / l, vx = (b0[0] - f0[0]) / w, vz = (b0[1] - f0[1]) / w; void b1;
    out = out.filter((_, i, a) => {
      const t = i - (i % 3); for (let k = 0; k < 3; k++) { const o = a[t + k] * 4, x = p[o] / 16 + cx - f0[0], z = p[o + 2] / 16 + cz - f0[1], u = x * ux + z * uz, v = x * vx + z * vz; if (u < -0.7 || u > l + 0.7 || v < -0.7 || v > w + 0.7) return true; if (k === 2 && [0, 1, 2].every((n) => { const q = a[t + n] * 4; return (p[q] / 16 + cx - f0[0]) * vx + (p[q + 2] / 16 + cz - f0[1]) * vz > w - 0.4; })) return true; }
      return false;
    }) as T;
  }
  return out;
}

const VERT = COMMON_VERT + 'attribute vec4 pos4; attribute vec4 tone; varying vec3 vW; varying vec4 vT; void main(){ vW=pos4.xyz; vT=tone; gl_Position=projectionMatrix*viewMatrix*vec4(vW,1.); }';
// walls, rails and stands: tone's last number is 0 paint, 1 sandstone, 2 concrete, 3 timber, 4 brick
const SOLID = COMMON_FRAG + /* glsl */ `
varying vec3 vW; varying vec4 vT;
void main(){
  REFLCLIP
  vec3 N=normalize(cross(dFdx(vW),dFdy(vW))), V=normalize(cameraPosition-vW); if(dot(N,V)<0.) N=-N;
  float px=max(length(dFdx(vW)),length(dFdy(vW))); int k=int(vT.w+.5); vec3 a=vT.rgb; float s=abs(N.x)>abs(N.z)?vW.z:vW.x;
  if(k==1){ float n=noise(vec2(s*.03,vW.y*.11)), b=noise(vec2(s*.006+.3,vW.y*.35)); a=mix(vec3(.40,.31,.21),vec3(.70,.58,.42),n)*(.72+.45*b); a=mix(a,vec3(.16,.17,.12),smoothstep(2.4,.6,vW.y)*.7); }
  else if(k==2){ a*=.86+.24*noise(vec2(s*.05,vW.y*.09)); a=mix(a,vec3(.20,.21,.15),smoothstep(1.6,.4,vW.y)*.65); }
  else if(k==3) a*=.8+.3*noise(vec2(s*.4,vW.y*.4));
  else if(k==4){ float c=floor(vW.y/.086); float m=max(step(.86,fract(vW.y/.086)),step(.94,fract(s/.24+mod(c,2.)*.5))); a*=.8+.4*h21(vec2(floor(s/.24+mod(c,2.)*.5),c)); a=mix(a,vec3(.62,.57,.50),m*smoothstep(.06,.02,px)); }
  if(uPlain>0.) a=mix(a,vec3(.74,.72,.67),uPlain); a*=1.-.25*uWet;
  vec3 c=lit(a,N,vW,.9)+a*vec3(1.,.82,.6)*uLamps*(k==1?.012:.04); if(uXray>.01) c=mix(c,c*.28+vec3(.012,.018,.026),uXray);
  gl_FragColor=vec4(fog(c,vW,cameraPosition),1.);
}`;
/** The swell: x its height above the tide at p, y how long since the crest passed (0 to 1 of a wave), z this wave's size. One field for
 *  the reef and the pool, so that a wave that clears the kerb carries on. uSea.xy points to sea. */
const SWELL = PAD_GLSL + /* glsl */ `
uniform int uSlot; uniform vec3 uSea; uniform float uDeck;
vec4 pad4(vec2 p){ vec4 b=uPadBox[uSlot]; return textureLod(uPadTex,vec3((p-b.xy)/b.z,float(uSlot)),0.); }
float swellH(){ return .10+1.5*pow(uWave,1.6); }
vec3 swell(vec2 p){
  vec2 q=p-uPadBox[uSlot].xy; float side=dot(q,vec2(-uSea.y,uSea.x)), s=dot(q,uSea.xy)+5.*sin(side*.061+uTime*.05)+2.6*sin(side*.157+1.7-uTime*.07)+1.1*sin(side*.41+.6);
  float ph=s/31.+uTime/8.5, w=fract(ph), id=floor(ph)+step(.9,w), size=.4+.75*fract(sin(id*12.9898)*43758.5453); size*=.8+.2*sin(side*.09+id*2.1);
  return vec3(size*(w>.9?smoothstep(1.,0.,(1.-w)*10.):exp(-w*3.2)),w,size);
}
`;
const FOAM = /* glsl */ `
// sandstone: rgb its colour, a its relief for a bump
vec4 stone(vec2 P,float y,float steep,float px){
  float n1=noise(P*.013), n2=noise(P*.047+.3), n3=noise(P*.19), n4=noise(P*.53+.2), bed=noise(vec2(dot(P,vec2(.7,.7))*.006,y*.55));
  vec3 a=mix(vec3(.30,.20,.11),vec3(.64,.49,.30),smoothstep(.28,.72,n1*.4+n2*.6)); a=mix(a,vec3(.60,.33,.12),smoothstep(.50,.72,n2*.5+bed*.5)*.65); a=mix(a,vec3(.62,.57,.48),smoothstep(1.6,4.2,y)*.6);
  a*=mix(1.,.45+.9*bed,clamp(steep*1.6,0.,1.))*(.55+.55*n3+.35*n4);
  // joints: two sets of parallel breaks, wandering, each running only so far
  vec2 w=vec2(noise(P*.031),noise(P*.031+.4))*3.4, j=mat2(.88,.47,-.47,.88)*(P+w); float f1=abs(fract(j.x/3.1)-.5)*3.1, f2=abs(fract(j.y/5.3)-.5)*5.3, on1=smoothstep(.42,.55,noise(vec2(floor(j.x/3.1)*.37,j.y*.006))), on2=smoothstep(.50,.60,noise(vec2(j.x*.006,floor(j.y/5.3)*.41+.2)));
  float cr=max(on1*smoothstep(.13+px*.4,.0,f1),on2*smoothstep(.10+px*.4,.0,f2)); a*=1.-.62*cr*smoothstep(1.5,.2,px);
  return vec4(a,n2*.30+n3*.16+n4*.07-cr*.10);
}
// foam as the sea draws it: solid where it is thick, a net of cells as it thins
float cells(vec2 p){ vec2 i=floor(p), f=fract(p); float a=9., b=9.; for(int y=-1;y<=1;y++) for(int x=-1;x<=1;x++){ vec2 o=vec2(x,y), h=fract(sin(vec2(dot(i+o,vec2(127.1,311.7)),dot(i+o,vec2(269.5,183.3))))*43758.5453), r=o+.5+.42*sin(6.283*h+uTime*.35)-f; float d=dot(r,r); if(d<a){ b=a; a=d; } else b=min(b,d); } return sqrt(b)-sqrt(a); }
float froth(vec2 p,float px){ vec2 a=p+uSea.xy*uTime*.3; float s=1.-smoothstep(.3,1.3,px); return .80+.20*mix(.5,smoothstep(0.,.55,cells(a*.8+vec2(noise(a*.05),noise(a*.05+.5))*3.)),s)+.16*(noise(a*.05)-.5)+.14*(noise(a*.23)-.5)*s; }
float lace(vec2 p,float k,float px){
  if(k<.004) return 0.; vec2 a=p+uSea.xy*uTime*.3, wv=vec2(noise(a*.027),noise(a*.027+.5))*4.+vec2(noise(a*.11),noise(a*.11+.5))*.9; a+=wv;
  float e1=1.-smoothstep(0.,.10+.50*k,cells(a*.42)), e2=1.-smoothstep(0.,.10+.55*k,cells(a*1.25+3.1)), n=noise(p*.018+.2)*.6+noise(p*.06)*.4; float net=max(e1,e2*.75); net=mix(net,.35+.4*k,smoothstep(.35,1.4,px));
  float dense=smoothstep(.95,.55,1.-k+(.5-n)*.75); return clamp(max(net*smoothstep(.0,.30,k+(n-.5)*.35),dense),0.,1.);
}
`;
const WATER = COMMON_FRAG + SWELL + FOAM + /* glsl */ `
varying vec3 vW; varying vec4 vT;
uniform int uBn; uniform vec4 uAxis[${MAXB}],uSize[${MAXB}],uKind[${MAXB}]; // uSea.z is 1 where the surf reaches
float sd(vec2 p){ vec4 b=uPadBox[uSlot]; return textureLod(uPadTex,vec3((p-b.xy)/b.z,float(uSlot)),0.).r; }
vec2 out2(vec2 p){ float e=.6; vec2 g=vec2(sd(p+vec2(e,0.))-sd(p-vec2(e,0.)),sd(p+vec2(0.,e))-sd(p-vec2(0.,e))); return g/max(length(g),1e-4); }
int basin(vec2 p){ int k=0; float m=1e9; for(int i=0;i<${MAXB};i++){ if(i>=uBn) break; vec2 d=p-uAxis[i].xy; float u=max(abs(dot(d,uAxis[i].zw))/uSize[i].x,abs(dot(d,vec2(-uAxis[i].w,uAxis[i].z)))/uSize[i].y); if(u<m){ m=u; k=i; } } return k; }
float line(float x,float w,float px){ return clamp((w-abs(x))/max(px,.01)+.5,0.,1.)*min(1.,2.*w/max(px,.01)); }
vec3 concrete(vec2 p,float d){ float n=noise(p*.045)*.6+noise(p*.21)*.4; vec3 c=mix(vec3(.46,.44,.39),vec3(.68,.65,.59),n); return c; }
void main(){
  vec4 bx=uPadBox[uSlot]; vec2 P=vW.xz; float d=sd(P); if(d>bx.w) discard;
  vec3 V=normalize(cameraPosition-vW), I=-V; float px=max(length(dFdx(vW)),length(dFdy(vW))); int k=d<-.9?int(pad4(P).b+.5):basin(P); vec4 A=uAxis[k], S=uSize[k], K=uKind[k]; int fl=int(K.x+.5);
  float wash=0., cloud=0.; vec2 on=out2(P);
  if(uSea.z>.5){ // what of a wave stands above the kerb runs on over it, thins as it goes, and leaves the water full of air
    vec3 w=swell(P+uSea.xy*((noise(P*.021)-.5)*9.+(noise(P*.09)-.5)*3.)); float over=max(0.,uTide+swellH()*w.z*1.15-(uDeck-.25)), in0=d<0.?max(0.,pad4(P).a):0., reach=over*17.*(.75+.5*noise(P*.013+w.z));
    wash=over>0.?smoothstep(reach,reach*.45-.2,in0)*exp(-w.y*3.)*(w.y>.93?0.:1.)*clamp(over*6.,0.,1.):0.; if(d>0.) wash*=smoothstep(-.2,.4,dot(on,uSea.xy));
    cloud=over>0.?smoothstep(reach*1.5,reach*.3,in0)*smoothstep(.35,.62,noise(P*.022-uSea.xy*uTime*.004)*.7+noise(P*.07)*.3+.12)*exp(-w.y*1.1)*clamp(over*4.,0.,1.):0.; }
  vec3 c;
  bool tiled=fl==0; float fb=tiled?.12:.30; // how far the water stands below the deck
  vec2 q=P+I.xz*(fb/max(V.y,.08)); bool wall=d<=0.&&sd(q)>0.;
  if(d>0.||wall){
    vec3 a=concrete(P,d); if(tiled) a=mix(vec3(.72,.67,.58),vec3(.80,.76,.68),noise(P*.09)); else if(fl==1) a=mix(a,vec3(.86,.86,.82),.72); else a*=mix(vec3(.80,.78,.70),vec3(1.),smoothstep(0.,1.2,d)*.8);
    vec3 n=vec3(0.,1.,0.); if(wall){ a*=tiled?.95:.7; n=vec3(-on.x,.15,-on.y); }
    else { a=mix(a,tiled?vec3(.90,.89,.85):a*1.15,step(d,.38)); if(tiled) a*=1.-.10*max(line(fract(dot(P,A.zw)/1.2)-.5,.01,px/1.2),line(fract(dot(P,vec2(-A.w,A.z))/1.2)-.5,.01,px/1.2)); }
    float damp=uSea.z>.5?smoothstep(.15,.7,dot(on,uSea.xy)*.6+noise(P*.02)*.5):step(d,.25)*.4; a*=1.-.35*damp;
    if(uSea.z>.5){ a*=.62+.5*noise(P*.13); a=mix(a,vec3(.12,.12,.06),smoothstep(.25,-.1,d)*.7); if(fl>1){ float back=smoothstep(.05,-.35,dot(on,uSea.xy)+(noise(P*.05)-.5)*.5)*smoothstep(.3,.12,pad4(P+on*(bx.w-d+1.5)).a); vec4 r=stone(P,vW.y,0.,px); a=mix(a,r.rgb*.86,back); } }
    if(uPlain>0.) a=mix(a,vec3(.78,.76,.71),uPlain);
    c=lit(a,normalize(n),vW,1.)+a*uLamps*vec3(1.,.8,.56)*(tiled?.16:.05); c+=sky(reflect(I,vec3(0.,1.,0.)))*damp*.10;
  } else {
    // ripples, finer in a sheltered pool; they fade as they fall under a pixel
    float amp=(tiled?.055:.075+.07*uWave), fade=1./(1.+px*2.); vec2 r1=q*.060+uWind*uTime*.010, r2=q*.093-uWind.yx*uTime*.012+.37, r3=q*.21+uWind.yx*uTime*.02; const float e=1./200.;
    float a1=noise(r1),a2=noise(r2),a3=noise(r3); vec2 g=(vec2(noise(r1+vec2(e,0.)),noise(r1+vec2(0.,e)))-a1)+(vec2(noise(r2+vec2(e,0.)),noise(r2+vec2(0.,e)))-a2)*.8+(vec2(noise(r3+vec2(e,0.)),noise(r3+vec2(0.,e)))-a3)*.4;
    vec3 n=normalize(vec3(-g.x*amp*14.*fade,1.,-g.y*amp*14.*fade)); vec3 R=refract(I,n,.75);
    // down to the floor or the wall, whichever the bent ray meets first
    float du=dot(q-A.xy,A.zw)/S.x*.5+.5, deep=mix(S.z,S.w,smoothstep(.1,.9,du)); if(fl>1) deep*=.72+.5*noise(q*.012+.2);
    float t=deep/max(-R.y,.2), hit=t; bool side=false; float f0=sd(q); for(int i=1;i<=8;i++){ float s=t*float(i)/8., f1=sd(q+R.xz*s); if(f1>0.){ hit=s-t/8.*f1/max(f1-f0,1e-3); side=true; break; } f0=f1; }
    vec2 b=q+R.xz*hit; float dep=side?-R.y*hit:deep; vec2 rel=b-A.xy; float u=dot(rel,A.zw), v=dot(rel,vec2(-A.w,A.z)); vec3 bed;
    float m1=noise(b*.017), m2=noise(b*.07+.4), m3=noise(b*.26);
    if(fl==0) bed=vec3(.42,.72,.84)*(.95+.07*m2); else if(fl==1) bed=vec3(.76,.84,.80)*(.84+.22*m1+.08*m3); else if(fl==3) bed=mix(vec3(.50,.43,.29),vec3(.74,.66,.47),m2)*(.86+.2*m3);
    else { bed=mix(vec3(.13,.15,.10),vec3(.30,.29,.19),smoothstep(.3,.7,m1*.6+m2*.4)); bed=mix(bed,vec3(.08,.13,.08),smoothstep(.45,.75,noise(b*.023+.6))*.6); bed*=.8+.4*m3; }
    if(side) bed*=fl==0?.92:.7;
    else { if(fl==0) bed*=1.-.12*max(line(fract(u/.5)-.5,.02,px/.5),line(fract(v/.5)-.5,.02,px/.5));
      if(K.y>.5){ float lw=2.*S.y/K.y, lv=(fract((v+S.y)/lw)-.5)*lw, on1=step(abs(u),S.x-1.8), mark=max(line(lv,.13,px)*on1,line(abs(u)-(S.x-1.8),.13,px)*line(lv,.5,px)); bed=mix(bed,fl==2?bed*.55:vec3(.035,.05,.10),mark*(fl==2?.5:.9)); } }
    float sh=shadowAt(vW,vec3(0.,1.,0.))*cloudShadow(vW), sun=max(uSunDir.y,0.); vec3 key=uSunCol*sun*sh;
    // the ripples' lenses: a net of light on the floor
    float c1=noise(b*.085+uWind*uTime*.016), c2=noise(b*.10-uWind.yx*uTime*.014+.3), net=pow(1.-abs(c1-c2),9.); net=fl>1?mix(.42,net,.45):net; net=mix(.42,net,smoothstep(.55,.08,px)*smoothstep(.1,1.3,dep)*(side?0.:.8));
    float path=hit+dep; vec3 ab=fl<2?vec3(.30,.060,.036):fl==3?vec3(.36,.075,.085):vec3(.95,.20,.19), thru=exp(-path*ab);
    vec3 glow=fl==0?vec3(.55,.95,1.)*uLamps*.75:fl==1?vec3(.55,.9,1.)*uLamps*.28:vec3(0.);
    c=bed*thru*(key*(.62+.9*net)+uSkyCol*.85+glow)+(fl<2?vec3(.012,.075,.085):vec3(.003,.050,.060))*(1.-thru.r)*(key*.6+uSkyCol+glow*.6);
    c=mix(c,vec3(.42,.66,.64)*(key*.36+uSkyCol*.7),cloud*.62);
    if(uPlain>0.) c=mix(c,vec3(.36,.52,.56)*(key*.6+uSkyCol),uPlain*.6);
    float fr=.02+.98*pow(1.-max(dot(n,V),0.),5.); vec3 M=reflect(I,n); M.y=abs(M.y); c=mix(c,sky(M)*(.75+.25*sh),clamp(fr*1.1,0.,1.));
    vec3 Hv=normalize(V+uSunDir); float nh=max(dot(n,Hv),0.); c+=uSunCol*(pow(nh,900.)*4.*fade+pow(nh,160.)*(fl>1?.10:.25))*sh*(1.-.8*uCloud)*smoothstep(-.02,.1,uSunDir.y);
    // lane ropes float on it, blue and white, red by the walls
    if(K.z>.5){ vec2 rs=q-A.xy; float su=dot(rs,A.zw), sv=dot(rs,vec2(-A.w,A.z)), lw=2.*S.y/K.y, g0=(sv+S.y)/lw, nl=floor(g0+.5), off=(g0-nl)*lw; if(nl>.5&&nl<K.y-.5){ float m=line(off,.075,px); vec3 rc=abs(su)>S.x-5.?vec3(.75,.10,.08):mix(vec3(.05,.20,.55),vec3(.88),step(.5,fract(su*.5))); c=mix(c,lit(rc,vec3(0.,1.,0.),vW,1.),m); } }
    // the shade under the coping, and froth where a wave has come in
    c*=mix(.80,1.,smoothstep(0.,-.45,sd(q)));
  }
  if(wash>.004){ float m=lace(P,clamp(wash*1.35,0.,1.),px); c=mix(c,vec3(.95,.98,.98)*(uSunCol*(.14+.42*max(uSunDir.y,0.))*shadowAt(vW,vec3(0.,1.,0.))+uSkyCol*.85)*froth(P,px),m*.94); }
  if(uXray>.01) c=mix(c,c*.3+vec3(.008,.016,.026),uXray);
  gl_FragColor=vec4(fog(c,vW,cameraPosition),1.);
}`;

/** Sydney's sandstone where the sea works on it: beds and joints, dry and gold on top, brown and weedy where it is wetted. */
const REEF = COMMON_FRAG + SWELL + FOAM + /* glsl */ `
varying vec3 vW; varying vec4 vT;
void main(){
  REFLCLIP
  vec2 P=vW.xz; vec4 F=pad4(P); if(F.r<uPadBox[uSlot].w-.35) discard; float px=max(length(dFdx(vW)),length(dFdy(vW)));
  float e=max(.45,px); vec2 g=vec2(pad4(P+vec2(e,0.)).b-pad4(P-vec2(e,0.)).b,pad4(P+vec2(0.,e)).b-pad4(P-vec2(0.,e)).b)/(2.*e);
  float steep=1.-1./sqrt(1.+dot(g,g)); vec4 r0=stone(P,vW.y,steep,px); float n1=noise(P*.013), n2=noise(P*.047+.3), t=max(.14,px); vec2 bump=vec2(stone(P+vec2(t,0.),vW.y,steep,px).a-r0.a,stone(P+vec2(0.,t),vW.y,steep,px).a-r0.a)/t;
  vec3 N=normalize(vec3(-g.x-bump.x*1.1,1.,-g.y-bump.y*1.1)), a=r0.rgb; a=mix(vec3(.60,.545,.44),a,smoothstep(.2,3.5,-F.g+(n2-.5)*3.));
  // wet to where the last wave ran, and dark with weed and mussels below that
  float up=vW.y-uTide, run=.35+swellH()*1.5, wet=smoothstep(run+.7,run*.5,up+(n2-.5)*.8)*max(F.a,.35); vec3 weed=mix(vec3(.060,.048,.030),vec3(.12,.13,.045),n1); a=mix(a,a*vec3(.46,.40,.35),wet); a=mix(a,weed*(.6+.8*r0.r),smoothstep(.75,.05,up+(n2-.5)*1.1)*.8*max(F.a,.25));
  if(uPlain>0.) a=mix(a,vec3(.74,.72,.67),uPlain);
  vec3 V=normalize(cameraPosition-vW), c=lit(a,N,vW,.92); c+=sky(reflect(-V,N))*wet*(.03+.25*pow(1.-max(dot(N,V),0.),4.)); c+=a*vec3(1.,.82,.6)*uLamps*.012;
  if(uXray>.01) c=mix(c,c*.28+vec3(.012,.018,.026),uXray); gl_FragColor=vec4(fog(c,vW,cameraPosition),1.);
}`;
/** The sea over the reef: its surface moves, so the rocks come out of it and go under. Clear at its margins, where the city's sea takes over. */
const SEA_VERT = COMMON_VERT + 'precision highp int; uniform float uWave; uniform sampler2D uNoise; float noise(vec2 p){return textureLod(uNoise,p,0.).r;}' + SWELL + /* glsl */ `
attribute vec4 pos4; varying vec3 vW; varying vec4 vS;
void main(){ vec2 P=pos4.xz; vec4 F=pad4(P), b=uPadBox[uSlot]; vec2 q=(P-b.xy)/b.z; float m=min(min(q.x,q.y),min(1.-q.x,1.-q.y))*b.z, rim=smoothstep(1.,16.,m);
  vec3 w=swell(P); float open=F.r<0.?step(F.a,9.):min(F.a,1.), y=uTide+.05+swellH()*w.x*open*rim; if(F.r<0.) y-=.12*F.a+.06; vW=vec3(P.x,y,P.y); vS=vec4(w,rim*open); gl_Position=projectionMatrix*viewMatrix*vec4(vW,1.); }`;
const SEA_FRAG = COMMON_FRAG + SWELL + FOAM + /* glsl */ `
varying vec3 vW; varying vec4 vS;
void main(){
  vec2 P=vW.xz; vec4 F=pad4(P), bx=uPadBox[uSlot]; if(F.r<bx.w+.02&&(vW.y<uDeck+.03||F.a>9.||(F.r>0.&&F.a<.45))) discard; float px=max(length(dFdx(vW)),length(dFdy(vW))); vec3 V=normalize(cameraPosition-vW), I=-V;
  vec2 q=(P-bx.xy)/bx.z; float m=min(min(q.x,q.y),min(1.-q.x,1.-q.y))*bx.z, rim=smoothstep(1.,16.,m+(noise(P*.02)-.5)*10.);
  const float e=1./220.; vec2 r1=P*.030+uWind*uTime*.008, r2=P*.085-uWind.yx*uTime*.012; float a1=noise(r1), a2=noise(r2); vec2 g=(vec2(noise(r1+vec2(e,0.)),noise(r1+vec2(0.,e)))-a1)*1.2+(vec2(noise(r2+vec2(e,0.)),noise(r2+vec2(0.,e)))-a2);
  vec3 Ng=normalize(cross(dFdx(vW),dFdy(vW))); if(Ng.y<0.) Ng=-Ng; vec3 n=normalize(Ng*1.2+vec3(-g.x,0.,-g.y)*(1.6+2.4*uWave)/(1.+px));
  // look through it to the rock
  float dep=max(vW.y-F.b,0.), dep2=max(vW.y-pad4(P+refract(I,vec3(0.,1.,0.),.75).xz*min(dep,3.)).b,0.), path=dep2*(1.+.6/max(V.y,.25)); vec3 thru=exp(-path*vec3(.85,.30,.27));
  float sh=shadowAt(vW,vec3(0.,1.,0.))*cloudShadow(vW), sun=max(uSunDir.y,0.); vec3 key=uSunCol*sun*sh;
  vec3 sw=swell(P+uSea.xy*((noise(P*.021)-.5)*7.+(noise(P*.09)-.5)*3.));
  float brk=smoothstep(.9+swellH()*2.6,.25,dep)*vS.w, fresh=exp(-sw.y*2.1)*sw.z*(sw.y>.93?.12:1.), k=brk*(.02+fresh*(.30+1.05*uWave)+.30*uWave); k=max(k,smoothstep(.40,.03,dep)*.42*(.35+.65*vS.w)); if(F.r<bx.w+1.2) k=max(k,fresh*vS.w*(.25+1.2*uWave)); k=clamp(k,0.,1.)*rim;
  vec3 bed=mix(vec3(.13,.12,.07),vec3(.36,.29,.18),smoothstep(.3,.75,noise(P*.05)*.6+noise(P*.017)*.4)), air=vec3(.10,.36,.38)*k; vec3 c=bed*thru*(key*.7+uSkyCol*.8)+(vec3(.012,.062,.080)+air*.55)*(1.-thru.r)*(key*.75+uSkyCol);
  if(uPlain>0.) c=mix(c,vec3(.36,.52,.56)*(key*.6+uSkyCol),uPlain*.6);
  float fr=.02+.98*pow(1.-max(dot(n,V),0.),5.); vec3 M=reflect(I,n); M.y=abs(M.y); c=mix(c,sky(M)*(.75+.25*sh),clamp(fr*1.15,0.,1.)); vec3 Hv=normalize(V+uSunDir); c+=uSunCol*pow(max(dot(n,Hv),0.),240.)*.7*sh*(1.-.8*uCloud)*smoothstep(-.02,.1,uSunDir.y);
  float f=lace(P,k,px); vec3 fc=vec3(.95,.98,.99)*(uSunCol*(.14+.42*max(dot(n,uSunDir),0.))*sh+uSkyCol*.85)*froth(P,px); c=mix(c,fc,f*.95);
  if(uXray>.01) c=mix(c,c*.3+vec3(.008,.016,.026),uXray);
  float al=max(smoothstep(4.6,1.7,dep),f)*rim; if(al<.004) discard; gl_FragColor=vec4(fog(c,vW,cameraPosition),al);
}`;
/** Boxes and quads, each vertex a place and a tone. */
class Solid {
  p: number[] = []; t: number[] = [];
  quad(a: number[], b: number[], c: number[], d: number[], tone: number[]) { for (const v of [a, b, c, a, c, d]) { this.p.push(v[0], v[1], v[2], 0); this.t.push(...tone); } }
  /** a box standing on (x, z) from y0 to y1, its length along (ux, uz) */
  box(x: number, z: number, ux: number, uz: number, l: number, w: number, y0: number, y1: number, tone: number[]) {
    const q = ([[-1, -1], [1, -1], [1, 1], [-1, 1]] as const).map(([a, b]) => [x + (ux * a * l) / 2 - (uz * b * w) / 2, z + (uz * a * l) / 2 + (ux * b * w) / 2]), at = (i: number, y: number) => [q[i % 4][0], y, q[i % 4][1]];
    for (let i = 0; i < 4; i++) this.quad(at(i, y0), at(i + 1, y0), at(i + 1, y1), at(i, y1), tone); this.quad(at(0, y1), at(1, y1), at(2, y1), at(3, y1), tone); this.quad(at(0, y0), at(1, y0), at(2, y0), at(3, y0), tone);
  }
  mesh(mat: THREE.Material, at: THREE.Vector3, r: number) {
    const g = new THREE.BufferGeometry(); g.setAttribute('pos4', new THREE.Float32BufferAttribute(this.p, 4)); g.setAttribute('tone', new THREE.Float32BufferAttribute(this.t, 4)); g.setDrawRange(0, this.p.length / 4); g.boundingSphere = new THREE.Sphere(at, r);
    const m = new THREE.Mesh(g, mat); m.matrixAutoUpdate = false; m.visible = false; return m;
  }
}
const STEEL = [0.8, 0.81, 0.8, 0], CONC = [0.62, 0.6, 0.54, 2], WHITE = [0.84, 0.84, 0.8, 2], ROCK = [0.5, 0.42, 0.3, 1], TIMBER = [0.36, 0.29, 0.22, 3], BRICK = [0.52, 0.27, 0.19, 4], SEAT = [0.16, 0.33, 0.47, 0], PAINT = [0.86, 0.85, 0.8, 0], POST = [0.40, 0.27, 0.16, 3];

interface Site extends PoolSite { x: number; z: number; r: number; rings: P2[][]; built?: { water: THREE.Mesh; solid: THREE.Mesh; all: THREE.Mesh[]; field: Uint16Array; box: THREE.Vector4; slot: number } }

export class Pools {
  sites: Site[] = (CITY.pools ?? []).map((p) => { const rings = p.basins.map((b) => local(b.ring)), all = rings.flat(), xs = all.map((q) => q[0]), zs = all.map((q) => q[1]), x0 = Math.min(...xs), x1 = Math.max(...xs), z0 = Math.min(...zs), z1 = Math.max(...zs); return { ...p, rings, x: (x0 + x1) / 2, z: (z0 + z1) / 2, r: Math.max(x1 - x0, z1 - z0) / 2 }; });
  private solidMat = new THREE.ShaderMaterial({ uniforms: { ...U }, vertexShader: VERT, fragmentShader: SOLID, side: THREE.DoubleSide }); private on: Site[] = [];
  constructor(private en: Engine) {}

  /** the pool being built (poolStaged) */ private making: Generator<void, void> | null = null;
  update() {
    if (!this.sites.length || !this.en.city.heightData) return; const c = this.en.rig.cam.position;
    // no site near and none drawn, which is most frames: nothing to choose
    if (!this.on.length && !this.making) { let any = false; for (const s of this.sites) if (Math.hypot(s.x - c.x, s.z - c.z, c.y) < NEAR) { any = true; break; } if (!any) return; }
    const near = this.sites.map((s) => ({ s, d: Math.hypot(s.x - c.x, s.z - c.z, c.y) })).filter((q) => q.d < NEAR && this.fits(q.s)).sort((a, b) => a.d - b.d).slice(0, SLOTS).map((q) => q.s);
    if (near.length === this.on.length && near.every((s) => this.on.includes(s))) return;
    // one new site a frame, so that flying up the coast does not stall
    const fresh = near.find((s) => !s.built); if (fresh && !STAGED) for (const _ of this.build(fresh));
    // and that one a few milliseconds a frame until it is done: an ocean bath takes a quarter of a second. Till then the bake's painted pool stands in, as it does farther off
    if (STAGED && (this.making || fresh)) { this.making ??= this.build(fresh!); const end = performance.now() + 3; while (performance.now() < end) if (this.making.next().done) { this.making = null; break; } if (this.making && near.filter((s) => s.built).length === this.on.length && this.on.every((s) => near.includes(s))) return; }
    const show = near.filter((s) => s.built); for (const s of this.on) if (!show.includes(s)) for (const o of s.built!.all) o.visible = false;
    const px = padTex.image.data as Uint16Array; show.forEach((s, i) => { const b = s.built!; b.slot = i; px.set(b.field, i * 4 * N * N); padUniforms.uPadBox.value[i].copy(b.box); padUniforms.uPadTop.value[i] = s.deck; for (const o of b.all) { const u = (o.material as THREE.ShaderMaterial).uniforms; if (u.uSlot) u.uSlot.value = i; o.visible = true; } });
    padUniforms.uPadN.value = show.length; padTex.needsUpdate = true; this.on = show; this.en.sDirty = true;
  }

  /** The bake's coarser ground, drawn far off and while the finer loads, stands at other heights: no wall would meet it. */
  private fits(s: Site) { const q = s.r + s.pad; return [-q, q].every((x) => [-q, q].every((z) => this.en.city.fine(s.x + x, s.z + z))); }
  private *build(s: Site): Generator<void, void> {
    const wild = !!s.ocean, size = 2 * (s.r + s.pad + (wild ? REACH : 1.5)), x0 = s.x - size / 2, z0 = s.z - size / 2, step = size / N, f = new Float32Array(N * N), m = new Float32Array(N * N), h = new Float32Array(N * N).fill(-9), open = new Float32Array(N * N), D = s.deck, seats = s.stand ? local(s.stand) : null, ground = (x: number, z: number) => this.en.city.height(x, z), P = (i: number, j: number): P2 => [x0 + (i + 0.5) * step, z0 + (j + 0.5) * step];
    // with sea all round, the swell comes from the east
    let sea = wild ? this.en.city.seaward(s.x, s.z) : null; if (wild && (!sea || (!sea[0] && !sea[1]))) sea = [1, 0];
    for (let j = 0; j < N; j++, yield) for (let i = 0; i < N; i++) { const [x, z] = P(i, j); let d = Infinity; for (const r of s.rings) d = Math.min(d, ringDistance(r, x, z)); if (seats) d = Math.min(d, Math.max(0.6, ringDistance(seats, x, z) + s.pad - 2.4)); f[j * N + i] = d; m[j * N + i] = d - s.pad; }
    const land = wild ? this.en.city.landMask(x0, z0, step, N) : null; yield; if (land && sea) yield* this.reef(s, sea, land, step, P, f, m, h, open);
    else for (let o = 0; o < N * N; o++) if (f[o] < -0.45) h[o] = Math.max(0, s.rings.findIndex((r) => ringDistance(r, ...P(o % N, Math.floor(o / N))) < 0));
    const field = new Uint16Array(4 * N * N), H = THREE.DataUtils.toHalfFloat; for (let o = 0; o < N * N; o++) { field[o * 4] = H(f[o]); field[o * 4 + 1] = H(m[o]); field[o * 4 + 2] = H(h[o]); field[o * 4 + 3] = H(open[o]); }
    const g = new Solid(), cutEdge = yield* this.trace(m, 0, P), deckEdge = wild ? yield* this.trace(f, s.pad, P) : cutEdge, face = s.basins[0].floor === 'white' ? WHITE : CONC;
    // the kerb stands in the rock; a pool inland has walls up to the ground it was cut from, or down below it
    if (wild) for (const run of deckEdge) for (let i = 0; i < run.length; i++) { const a = run[i], b = run[(i + 1) % run.length]; g.quad([a[0], -3.2, a[1]], [b[0], -3.2, b[1]], [b[0], D, b[1]], [a[0], D, a[1]], face); }
    else for (const run of cutEdge) for (let i = 0; i < run.length; i++) { const a = run[i], b = run[(i + 1) % run.length], ha = ground(...a), hb = ground(...b), up = (ha + hb) / 2 > D; g.quad([a[0], up ? D - 0.05 : Math.min(ha, 1) - 2.5, a[1]], [b[0], up ? D - 0.05 : Math.min(hb, 1) - 2.5, b[1]], [b[0], up ? hb + 0.35 : D, b[1]], [a[0], up ? ha + 0.35 : D, a[1]], up ? BRICK : face); }
    // where the coast itself crosses the cut, the rock falls faster than the ground: close the gap between them
    if (land) for (const run of cutEdge) for (let i = 0; i < run.length; i++) { const a = run[i], b = run[(i + 1) % run.length], on = (p: P2) => { const u = Math.floor((p[0] - x0) / step), v = Math.floor((p[1] - z0) / step); for (let q = -2; q <= 2; q++) for (let w = -2; w <= 2; w++) if (land[Math.min(N - 1, Math.max(0, v + q)) * N + Math.min(N - 1, Math.max(0, u + w))]) return true; return false; }; if (on(a) || on(b)) g.quad([a[0], -3.2, a[1]], [b[0], -3.2, b[1]], [b[0], ground(...b) + 0.05, b[1]], [a[0], ground(...a) + 0.05, a[1]], ROCK); }
    yield; if (s.rail) this.rail(g, s, deckEdge, sea, D);
    yield;
    s.basins.forEach((b, i) => this.fittings(g, b, s.rings[i], D));
    if (s.stand) this.stand(g, local(s.stand), D);
    if (s.boardwalk) this.boardwalk(g, s.rings[0], sea, D);
    const at = new THREE.Vector3(s.x, D, s.z), solid = g.mesh(this.solidMat, at, size); solid.renderOrder = 7;
    const w = new Solid(); w.quad([x0, D, z0], [x0 + size, D, z0], [x0 + size, D, z0 + size], [x0, D, z0 + size], [0, 0, 0, 0]);
    const kinds = ['tiles', 'white', 'rock', 'sand'], ax: THREE.Vector4[] = [], sz: THREE.Vector4[] = [], kd: THREE.Vector4[] = [];
    for (let i = 0; i < MAXB; i++) { const b = s.basins[i], o = b ? ringBox(s.rings[i]) : null; ax.push(o ? new THREE.Vector4(o.x, o.z, o.ux, o.uz) : new THREE.Vector4(0, 0, 1, 0)); sz.push(o ? new THREE.Vector4(o.hl, o.hw, ...b.deep) : new THREE.Vector4(1, 1, 1, 1)); kd.push(b ? new THREE.Vector4(kinds.indexOf(b.floor), b.lanes ?? 0, b.ropes ? 1 : 0, 0) : new THREE.Vector4()); }
    const own = () => ({ uSlot: { value: 0 }, uDeck: { value: D }, uSea: { value: new THREE.Vector3(sea?.[0] ?? 0, sea?.[1] ?? 0, sea ? 1 : 0) } });
    const mat = new THREE.ShaderMaterial({ uniforms: { ...U, ...padUniforms, ...own(), uBn: { value: Math.min(MAXB, s.basins.length) }, uAxis: { value: ax }, uSize: { value: sz }, uKind: { value: kd } }, vertexShader: VERT, fragmentShader: WATER, side: THREE.DoubleSide });
    const water = w.mesh(mat, at, size); water.renderOrder = 5;
    const all = [water, solid]; this.en.casters.push(solid);
    if (wild) {
      const rock = yield* this.grid(N, (i, j) => { const [x, z] = P(i, j); return [x, h[j * N + i], z]; }, (o) => m[o] < 0.7 && h[o] > -2.6 && f[o] > s.pad - 1.2, new THREE.ShaderMaterial({ uniforms: { ...U, ...padUniforms, ...own() }, vertexShader: VERT, fragmentShader: REEF, side: THREE.DoubleSide }), at, size); rock.renderOrder = 6; this.en.casters.push(rock);
      const surf = yield* this.grid(SHEET, (i, j) => [x0 + ((i + 0.5) / SHEET) * size, 0, z0 + ((j + 0.5) / SHEET) * size], () => true, new THREE.ShaderMaterial({ uniforms: { ...U, ...padUniforms, ...own() }, vertexShader: SEA_VERT, fragmentShader: SEA_FRAG, side: THREE.DoubleSide, transparent: true, depthWrite: false }), at, size); surf.renderOrder = 10; all.push(rock, surf);
    }
    for (const o of all) o.userData.land = true; this.en.scene.add(...all); s.built = { water, solid, all, field, box: new THREE.Vector4(x0, z0, size, s.pad), slot: 0 };
  }

  /** The rock round an ocean bath. To seaward it lies mostly under the lowest tide, ledges and boulders standing out of it, and
   *  sinks away over some thirty metres; to landward it climbs to the ground the bake drew. */
  private *reef(s: Site, sea: P2, land: Uint8Array, step: number, P: (i: number, j: number) => P2, f: Float32Array, m: Float32Array, h: Float32Array, open: Float32Array): Generator<void, void> {
    const D = s.deck, S = (a: number, b: number, v: number) => { const t = Math.min(1, Math.max(0, (v - a) / (b - a))); return t * t * (3 - 2 * t); }, bank = s.bank ?? 7;
    // how much of the ground about is land, over some five metres: the coast as a slope, not a step
    let L = Float32Array.from(land); const w = Math.max(1, Math.round(2.6 / step)); for (let pass = 0; pass < 2; pass++) for (const [di, dj] of [[1, 0], [0, 1]]) { const q = new Float32Array(N * N); for (let j = 0; j < N; j++, yield) for (let i = 0; i < N; i++) { let t = 0, n = 0; for (let e = -w; e <= w; e++) { const a = i + e * di, b = j + e * dj; if (a < 0 || b < 0 || a >= N || b >= N) continue; t += L[b * N + a]; n++; } q[j * N + i] = t / n; } L = q; }
    const stones = this.stones(s, sea);
    for (let j = 0; j < N; j++, yield) for (let i = 0; i < N; i++) {
      const o = j * N + i, [x, z] = P(i, j), gx = f[j * N + Math.min(N - 1, i + 4)] - f[j * N + Math.max(0, i - 4)], gz = f[Math.min(N - 1, j + 4) * N + i] - f[Math.max(0, j - 4) * N + i], l = Math.hypot(gx, gz) || 1, dir = S(-0.35, 0.35, (gx * sea[0] + gz * sea[1]) / l), k = Math.max(dir, 1 - S(0.15, 0.6, L[o])), e = Math.max(0, f[o] - s.pad);
      const u = x * 0.8 + z * 0.6, v = -x * 0.6 + z * 0.8, cut = bank + 3 * rough(u / 7, v / 7) + (REACH - 14 - bank) * k + 6 * (rough(u / 11 + 5, v / 11) - 0.5) * k; m[o] = f[o] - s.pad - cut;
      let rel = (rough(u / 9, v / 6) - 0.5) * 1.1 + (rough(u / 3.4, v / 2.6) - 0.5) * 0.5 + (rough(u / 1.1, v / 1.3) - 0.5) * 0.22; rel += Math.max(0, rough(u / 12 + 9, v / 8 + 4) - 0.62) * 7;
      const out = -1.65 - 2.3 * S(9, 32, e), shore = D - 0.12 + 0.05 * e, base = shore * (1 - k) + out * k; let y = base + rel * (0.35 + 0.65 * k); { const q = y / 0.42, i = Math.floor(q); y = (i + S(0.25, 0.75, q - i)) * 0.42; }
      for (const b of stones) { const dx = x - b.x, dz = z - b.z; if (Math.abs(dx) > b.l * 1.5 || Math.abs(dz) > b.l * 1.5) continue; const p = (dx * b.c + dz * b.s) / b.l, q = (-dx * b.s + dz * b.c) / b.w; let t = b.h * (1 + 0.22 * p * b.f[0][2] + 0.22 * q * b.f[1][2]); for (const [nx, nz, a] of b.f) t = Math.min(t, (0.82 + 0.16 * a - p * nx - q * nz) * b.h * 2.6); t -= 0.16 * rough(x / 0.7, z / 0.7); if (t > 0) y = Math.max(y, Math.max(b.y, base - 0.5) + t); }
      const g = this.en.city.height(x, z), edge = -3.6 + (g + 3.6) * S(0.3, 0.7, L[o]), t = S(0, k > 0.5 ? 9 : bank, -m[o]); y = edge + (y - edge) * t; y += 0.16 * (1 - S(0, 1.6, -m[o])); if (m[o] > 0) y = land[o] ? edge + 0.16 - 0.4 * m[o] : -3.6;
      if (f[o] < s.pad - 0.2) y = Math.min(y, D - 0.5); else if (e < 2.5) y = Math.min(y, D - 0.05 + e * (k > 0.5 ? 0.5 : 1.2)); h[o] = y; open[o] = k * (0.35 + 0.65 * dir);
      if (f[o] < -0.45) h[o] = Math.max(0, s.rings.findIndex((r) => ringDistance(r, x, z) < 0)); // in a pool, which one
      if (f[o] < 0) { let n = 0; while (n < 400) { const a = Math.round(i + (sea[0] * n * 0.5) / step), b = Math.round(j + (sea[1] * n * 0.5) / step); if (a < 0 || b < 0 || a >= N || b >= N || f[b * N + a] >= 0) break; n++; } open[o] = n * 0.5; }
    }
    // take the grid's teeth off the ledges
    const c = h.slice(); for (let j = 1; j < N - 1; j++) for (let i = 1; i < N - 1; i++) { const o = j * N + i; if (f[o] < s.pad) continue; h[o] = (c[o] * 4 + (c[o - 1] + c[o + 1] + c[o - N] + c[o + N]) * 2 + c[o - N - 1] + c[o - N + 1] + c[o + N - 1] + c[o + N + 1]) / 16; }
  }
  /** Boulders: those a site names, measured from its middle, and a scatter of small ones along the seaward side. */
  private stones(s: Site, sea: P2) {
    // each is a block broken to seven faces, tilted on top
    const faces = (n: number) => Array.from({ length: 7 }, (_, i) => { const r = rough(n * 5.7 + i * 2.3, n * 1.9), a = ((i + 0.7 * r) * 2 * Math.PI) / 7; return [Math.cos(a), Math.sin(a), 2 * rough(n * 3.3 + 40, i * 4.1) - 1]; });
    const out = (s.rocks ?? []).map(([e, n, l, w, h, a], i) => ({ x: s.x + e, z: s.z - n, l: l / 2, w: w / 2, h, y: -0.9, c: Math.cos((a * Math.PI) / 180), s: -Math.sin((a * Math.PI) / 180), f: faces(i + 100) }));
    for (let i = 0; i < 40; i++) { const r = (n: number) => rough(i * 7.3 + n * 3.1 + s.x, i * 3.7 + s.z), a = Math.atan2(sea[1], sea[0]) + (rough(Math.floor(i / 5) * 9.1 + s.x, s.z) - 0.5) * 5 + (r(1) - 0.5) * 0.7, d = s.r * (0.75 + 0.5 * r(2)) + 3 + 16 * r(3), l = 0.6 + 4.2 * r(4) * r(5), t = r(6) * 3.1, x = s.x + Math.cos(a) * d, z = s.z + Math.sin(a) * d; if (Math.min(...s.rings.map((q) => ringDistance(q, x, z))) < s.pad + l) continue; out.push({ x, z, l, w: l * (0.6 + 0.35 * r(7)), h: 0.45 + l * 0.7, y: -0.9, c: Math.cos(t), s: Math.sin(t), f: faces(i) }); }
    return out;
  }
  /** A square grid of points, with the cells kept whose corners all pass. */
  private *grid(n: number, at: (i: number, j: number) => number[], keep: (o: number) => boolean, mat: THREE.Material, mid: THREE.Vector3, r: number): Generator<void, THREE.Mesh<THREE.BufferGeometry, THREE.Material>> {
    const id = new Int32Array(n * n).fill(-1), p: number[] = [], ix: number[] = [], v = (i: number, j: number) => { const o = j * n + i; if (id[o] < 0) { id[o] = p.length / 4; const q = at(i, j); p.push(q[0], q[1], q[2], 0); } return id[o]; };
    for (let j = 0; j < n - 1; j++, yield) for (let i = 0; i < n - 1; i++) { const o = j * n + i; if (!keep(o) || !keep(o + 1) || !keep(o + n) || !keep(o + n + 1)) continue; const a = v(i, j), b = v(i + 1, j), c = v(i + 1, j + 1), d = v(i, j + 1); ix.push(a, d, b, b, d, c); }
    const g = new THREE.BufferGeometry(); g.setAttribute('pos4', new THREE.Float32BufferAttribute(p, 4)); g.setAttribute('tone', new THREE.Float32BufferAttribute(new Float32Array(p.length), 4)); g.setIndex(new THREE.Uint32BufferAttribute(ix, 1)); g.boundingSphere = new THREE.Sphere(mid, r);
    const o = new THREE.Mesh(g, mat); o.matrixAutoUpdate = false; o.visible = false; return o;
  }

  /** The closed lines where a field crosses a level, with less of it on one side all the way round (marching squares). */
  private *trace(f: Float32Array, level: number, P: (i: number, j: number) => P2): Generator<void, P2[][]> {
    const next = new Map<string, string>(), at = new Map<string, P2>(), key = (e: number, i: number, j: number) => `${e}:${i}:${j}`;
    for (let j = 0; j < N - 1; j++, yield) for (let i = 0; i < N - 1; i++) {
      const o = j * N + i, v = [f[o] - level, f[o + 1] - level, f[o + N + 1] - level, f[o + N] - level], n = v.filter((q) => q < 0).length; if (!n || n === 4) continue;
      const c: P2[] = [P(i, j), P(i + 1, j), P(i + 1, j + 1), P(i, j + 1)], ks = [key(0, i, j), key(1, i + 1, j), key(0, i, j + 1), key(1, i, j)];
      // each crossing from inside to out begins a stretch that ends at the next crossing back in, going round the cell
      for (let e = 0; e < 4; e++) if (v[e] < 0 && v[(e + 1) % 4] >= 0) { let q = (e + 1) % 4; while (!(v[q] >= 0 && v[(q + 1) % 4] < 0)) q = (q + 1) % 4; const a = c[e], b = c[(e + 1) % 4], t = v[e] / (v[e] - v[(e + 1) % 4]); at.set(ks[e], [a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t]); next.set(ks[e], ks[q]); }
    }
    const left = new Set(at.keys()), runs: P2[][] = [];
    for (const k0 of at.keys()) { if (!left.has(k0)) continue; const run: P2[] = []; let k = k0; while (left.has(k)) { left.delete(k); run.push(at.get(k)!); k = next.get(k)!; } if (run.length > 7) runs.push(run); }
    return runs;
  }
  /** Posts and two rails along the deck's edge where it stands over the sea. */
  private rail(g: Solid, s: Site, edge: P2[][], sea: P2 | null, D: number) {
    for (const run of edge) {
      let last: P2 | null = null, gone = Infinity;
      for (let i = 0; i <= run.length; i++) {
        const p = run[i % run.length], q = run[(i + 1) % run.length], l = Math.hypot(q[0] - p[0], q[1] - p[1]); gone += l; if (gone < (s.rail === 'chain' ? 3.2 : 2.2)) continue; gone = 0;
        // step in from the edge, toward the pool
        let best: P2 = p, bd = Infinity; for (let a = 0; a < 8; a++) { const t: P2 = [p[0] + Math.cos((a * Math.PI) / 4) * 0.3, p[1] + Math.sin((a * Math.PI) / 4) * 0.3], d = Math.min(...s.rings.map((r) => ringDistance(r, ...t))); if (d < bd) { bd = d; best = t; } }
        const ox = p[0] - best[0], oz = p[1] - best[1], out = sea && (sea[0] || sea[1]) ? (ox * sea[0] + oz * sea[1]) / 0.3 : 1; if (out < 0.15) { last = null; continue; }
        const chain = s.rail === 'chain'; if (chain) g.box(best[0], best[1], 1, 0, 0.2, 0.2, D - 0.2, D + 0.95, POST); else g.box(best[0], best[1], 1, 0, 0.07, 0.07, D, D + 1, STEEL);
        if (last) { const dx = best[0] - last[0], dz = best[1] - last[1], L = Math.hypot(dx, dz); if (L > 0.1 && L < 4.6 && chain) for (let c = 0; c < 6; c++) { const t0 = c / 6, t1 = (c + 1) / 6, y = (t: number) => D + 0.86 - 1.1 * t * (1 - t), x0 = last[0] + dx * t0, z0 = last[1] + dz * t0, x1 = last[0] + dx * t1, z1 = last[1] + dz * t1; g.quad([x0, y(t0), z0], [x1, y(t1), z1], [x1, y(t1) + 0.06, z1], [x0, y(t0) + 0.06, z0], PAINT); } else if (L > 0.1 && L < 4.6) for (const y of [0.5, 0.96]) g.box((best[0] + last[0]) / 2, (best[1] + last[1]) / 2, dx / L, dz / L, L, 0.04, D + y, D + y + 0.04, STEEL); }
        last = best;
      }
    }
  }
  /** Starting blocks at one end, and a boom across the middle. */
  private fittings(g: Solid, b: PoolBasin, r: P2[], D: number) {
    const o = ringBox(r), at = (u: number, v: number): P2 => [o.x + o.ux * u - o.uz * v, o.z + o.uz * u + o.ux * v];
    if (b.blocks && b.lanes) for (let i = 0; i < b.lanes; i++) { const p = at(o.hl + 0.55, ((i + 0.5) / b.lanes) * 2 * o.hw - o.hw); g.box(p[0], p[1], o.ux, o.uz, 0.7, 0.55, D, D + 0.6, PAINT); }
    if (b.boom) { const p = at(0, 0); g.box(p[0], p[1], o.ux, o.uz, 1.3, 2 * o.hw, D - 0.5, D + 0.1, PAINT); for (const e of [-0.6, 0.6]) { const q = at(e, 0); g.box(q[0], q[1], o.ux, o.uz, 0.05, 2 * o.hw, D + 0.1, D + 0.16, SEAT); } }
  }
  /** Rows of seats rising from the pool, under a shade on raked columns. */
  private stand(g: Solid, r: P2[], D: number) {
    const [f0, f1, , b0] = r, l = Math.hypot(f1[0] - f0[0], f1[1] - f0[1]), w = Math.hypot(b0[0] - f0[0], b0[1] - f0[1]), ux = (f1[0] - f0[0]) / l, uz = (f1[1] - f0[1]) / l, vx = (b0[0] - f0[0]) / w, vz = (b0[1] - f0[1]) / w, rows = 8, dep = w / rows, at = (u: number, v: number): P2 => [f0[0] + ux * u + vx * v, f0[1] + uz * u + vz * v];
    for (let i = 0; i < rows; i++) {
      const c = at(l / 2, dep * (i + 0.5)), top = D + 1 + i * 0.45; g.box(c[0], c[1], ux, uz, l, dep, D - 1, top, i ? CONC : BRICK);
      for (let k = 0; k < 5; k++) { const q = at((l * (k + 0.5)) / 5, dep * (i + 0.62)); g.box(q[0], q[1], ux, uz, l / 5 - 1.3, 0.4, top, top + 0.42, SEAT); }
    }
    for (const u of [0.15, l - 0.15]) { const c = at(u, w / 2); g.box(c[0], c[1], ux, uz, 0.3, w, D - 1, D + 5, BRICK); }
    const y0 = D + 7.4, y1 = D + 8.6, a = at(-0.6, -1.6), b = at(l + 0.6, -1.6), c = at(l + 0.6, w), d = at(-0.6, w);
    for (const h of [0, 0.22]) g.quad([a[0], y1 + h, a[1]], [b[0], y1 + h, b[1]], [c[0], y0 + h, c[1]], [d[0], y0 + h, d[1]], PAINT); g.quad([a[0], y1, a[1]], [b[0], y1, b[1]], [b[0], y1 + 0.22, b[1]], [a[0], y1 + 0.22, a[1]], STEEL);
    for (let k = 0; k <= 6; k++) { const p = at((l * k) / 6, w - 0.4); g.box(p[0], p[1], ux, uz, 0.22, 0.22, D, y0 + 0.1, STEEL); }
  }
  /** Wylie's boardwalk: decking on tall timber posts along the two sides away from the sea. */
  private boardwalk(g: Solid, r: P2[], sea: P2 | null, D: number) {
    const o = ringBox(r), y = D + 4.2, sides: [number, number, number, number, number, number][] = [[o.ux, o.uz, -o.uz, o.ux, o.hl, o.hw], [-o.uz, o.ux, o.ux, o.uz, o.hw, o.hl]];
    for (const [ax, az, nx, nz, half, off] of sides) {
      const k = sea && nx * sea[0] + nz * sea[1] > 0 ? -1 : 1, m = off + 5, L = 2 * half + 10, cx = o.x + nx * k * m, cz = o.z + nz * k * m; g.box(cx, cz, ax, az, L, 3, y - 0.25, y, TIMBER);
      for (let u = -L / 2 + 0.3; u <= L / 2; u += 3) for (const e of [-1.35, 1.35]) { const px = cx + ax * u + nx * e, pz = cz + az * u + nz * e; g.box(px, pz, ax, az, 0.2, 0.2, Math.min(D, this.en.city.height(px, pz)) - 1, y + 1.05, TIMBER); }
      for (const e of [-1.35, 1.35]) for (const h of [0.55, 1]) g.box(cx + nx * e, cz + nz * e, ax, az, L, 0.08, y + h, y + h + 0.07, PAINT);
    }
  }
}
