/**
 * Which year the buildings are drawn in (years.ts). Each vertex of a building carries the year it was built, and in the years
 * shown before that it is not there; in the year itself it rises. All of it is behind the define ERA, set only while a slider is
 * out (setEra), so that the map in real time runs the shaders it always did.
 *
 * `era`, four bytes: the year, since 1787; the kind (tools/years/bake_years.py); and for a landmark's stages the year they went,
 * 0 for never, and which landmark. Kinds: 0 not known, 1 estimated, 2 dated, 3 a landmark that has stages of its own (its first
 * byte says which), 4 one of those stages, 5 one that is there at once, as new paint is. A vertex with no such bytes reads as 0: not known, always there.
 * For kinds 0 to 2 the third byte is the year a plan takes the building away, 0 for none, and a last byte of 1 marks the plan itself (ahead.ts).
 */
import * as THREE from 'three';
export const ERA_BASE = 1787, ERA_OFF = 9999, ERA_SITES = 4, ERA_SPANS = 12;
export const ERA_U = {
  /** the year shown, since ERA_BASE, with its fraction; ERA_OFF for today */ uYear: { value: ERA_OFF },
  /** 1 to draw what is not dated as plain pale shapes */ uPale: { value: 0 },
  /** each such landmark's own year, or under 0 while it is drawn as the city's tiles have it */ uSiteYear: { value: new Float32Array(ERA_SITES).fill(-1) },
  /** the dated bridges' boxes (x0, z0, x1, z1) and years, whose road decks are the ground's */ uSpanBox: { value: Array.from({ length: ERA_SPANS }, () => new THREE.Vector4(1, 1, -1, -1)) }, uSpanYear: { value: new Float32Array(ERA_SPANS) },
};
/** GLSL for a deck's fragment at `at` (x, z): gone before its bridge was built. */
export const SPAN_FRAG = /* glsl */ `
#ifdef ERA
uniform float uYear; uniform vec4 uSpanBox[${ERA_SPANS}]; uniform float uSpanYear[${ERA_SPANS}];
bool noSpan(vec2 at){ for(int i=0;i<${ERA_SPANS};i++){ vec4 b=uSpanBox[i]; if(uYear<uSpanYear[i]-.5&&at.x>b.x&&at.x<b.z&&at.y>b.y&&at.y<b.w) return true; } return false; }
#endif
`;
export const ERA_HEAD = /* glsl */ `
#ifdef ERA
attribute vec4 era; uniform float uYear,uPale,uSiteYear[${ERA_SITES}]; varying float vPale;
#endif
`;
/** GLSL, with `p` the point, `vA` the building's bytes and `vH` its height above the ground in metres: lowers the point to how much of the building is up (`up`). */
export const ERA_VERT = /* glsl */ `
#ifdef ERA
  vec4 er=floor(era*255.+.5); float up=1.; vPale=er.y<1.5?uPale:0.;
  if(er.y>3.5){ float y=uSiteYear[int(er.w)]; up=y<0.?0.:er.y>4.5?step(er.x-.5,y):smoothstep(er.x-1.,er.x,y); if(er.z>.5&&y>=er.z-.5) up=0.; }
  else if(er.y>2.5) up=uSiteYear[int(er.x)]<0.?1.:0.;
  else if(er.y>.5) up=smoothstep(er.x-1.,er.x,uYear);
  if(er.y<2.5){ if(er.z>.5&&uYear<9000.) up*=1.-smoothstep(er.z-1.,er.z,uYear); if(er.w>.5) vPale=-1.; }
  p.y-=max(vH,0.)*(1.-up)/2047.9375;
#endif
`;
/** Compile the years into these materials, or out of them. */
export function setEra(mats: THREE.ShaderMaterial[], on: boolean): void {
  for (const m of mats) { if (!!m.defines?.ERA === on) continue; m.defines = { ...m.defines }; if (on) m.defines.ERA = 1; else delete m.defines.ERA; m.needsUpdate = true; }
}
