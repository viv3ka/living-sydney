/** The tint of clear glass (tools/bake/cities/painted.py CLEAR): panes you see through, which buildings.ts draws over the solid city. */
export const CLEAR = 19;
/** A building tile's triangles as [solid, clear], or null when it has no clear glass, as nearly every tile has none. a: style,
 *  chance, height, tint for each vertex; a piece carries one tint, so a triangle's first corner tells. */
export function splitClear<T extends Uint16Array | Uint32Array>(a: Uint8Array, idx: T): [T, T] | null {
  let any = false; for (let i = 3; i < a.length && !any; i += 4) any = a[i] === CLEAR;
  if (!any) return null; let n = 0; for (let k = 0; k < idx.length; k += 3) if (a[idx[k] * 4 + 3] === CLEAR) n += 3;
  const make = (l: number) => new (idx.constructor as Uint32ArrayConstructor)(l) as T, solid = make(idx.length - n), clear = make(n); let s = 0, c = 0;
  for (let k = 0; k < idx.length; k += 3) if (a[idx[k] * 4 + 3] === CLEAR) { clear[c++] = idx[k]; clear[c++] = idx[k + 1]; clear[c++] = idx[k + 2]; } else { solid[s++] = idx[k]; solid[s++] = idx[k + 1]; solid[s++] = idx[k + 2]; }
  return [solid, clear];
}
/** The storeys behind a hand-built tower's glass, so its lights at night keep to rooms and floors. Each tower's glass has a colour
 *  of its own (tools/bake/cities/<city>_<name>.py), which is how the shader knows it: [floor to floor, the height above the sea of
 *  one floor line, a window's width], in metres. Where a model draws each storey's glass as a strip of its own, the line is one no
 *  strip crosses. A colour not here is a shop's, a lobby's or an old building's, and is lit as one. */
export const STOREYS: Record<string, [number, number, number]> = {
  '6a7884': [3.78, 25, 1.7], '33424f': [3.78, 25, 1.7],                                     // Quay Quarter Tower
  '2f4258': [3.6325, 64.9, 2.03], '28394c': [3.6325, 64.9, 2.03],                           // Governor Phillip and Governor Macquarie Towers
  '2e3a48': [4, 35.5, 1.7], '7d9db6': [4, 35.5, 1.6], '8aaec6': [4, 35.5, 1.6],             // Chifley Tower
  '93b3ca': [4, 62.1, 1.5], '9fb8c9': [4, 62.1, 1.5],                                       // Chifley South
  '3b4351': [4.0278, 44.6, 1.2], '30353d': [4.0278, 44.6, 1.2],                             // Deutsche Bank Place
  '4d5f6e': [3.72, 39.39, 1.6], '41525f': [2.85, 35.48, 1.6],                               // Aurora Place, its tower and its apartments
  '2b2f33': [3.5, 37, 1.6],                                                                 // MLC Centre
  '2d3945': [3.415, 3, 1.5],                                                                // Australia Square
  '5d7998': [3.3724, 39.6, 1.7],                                                            // Crown Sydney
  '26313a': [3.2, 31.8, 1.75],                                                              // One Central Park
  '3a4248': [3.7, 24, 1.5], '33506a': [3.7, 24, 1.5],                                       // beside Sydney Tower: the blocks and the elliptical tower
  '3a444e': [2.97, 21.1, .97],                                                              // the Manchester Unity Building, Melbourne
  '3d6a66': [3.48, 52.3, 1.95],                                                             // the Century Building, Melbourne
  '414b50': [3.4, 30.6, 2.9], '4b5a66': [3.54, 36.55, 2.7],                                 // the Nicholas and T&G Buildings, Melbourne
  '343e46': [3.8, 17.5, 2], '6e8f95': [2.7, 15.2, 1.5],                                     // Melbourne's former General Post Office, and the glass block behind it
  '28303a': [3.4, 37.6, 2.19], '2c343a': [3.75, 36.2, 3],                                   // the Old Melbourne Gaol: the cells, and the entrance ranges
};
const f = (v: number) => (Number.isInteger(v) ? v + '.' : String(v));
/** storeys(c): a tower's row for its glass (red, green, blue, 0 to 255), or zeros. roomLight: the light in a pane at height y and
 *  u metres along its wall, seen along D with the wall facing N; px is a pixel's size there. */
export const GLASS_FRAG = /* glsl */ `
vec3 storeys(vec3 c){ int k=int(c.r+.5)*65536+int(c.g+.5)*256+int(c.b+.5);
${Object.entries(STOREYS).map(([k, r]) => `  if(k==${parseInt(k, 16)}) return vec3(${r.map(f).join(',')});`).join('\n')}
  return vec3(0.); }
vec3 roomLight(vec3 s,float u,float y,vec3 D,vec3 N,float work,float px){
  float v=(y-s.y)/s.x, n=floor(v), h=fract(v)*s.x;
  // a storey is lit from end to end, in part, on every side of the tower alike, or for a few who are still at it; more of them in working hours
  float share=mix(.27,.8,work), a=h21(vec2(n,s.x*17.)), fill=a<share*.35?.96:a<share*1.6?.42:.05;
  float w=s.z*(2.+floor(h21(vec2(n*1.7,s.x*31.))*3.)), room=floor(u/w), id=h21(vec2(room,n*7.+s.x));   // rooms of two to four windows, as wide as each other on a floor
  float on=step(id,fill), dim=.55+.45*h21(vec2(room+.5,n));
  // a tenant keeps one kind of lamp over a few floors
  float t=h21(vec2(floor((n+1.)/3.),s.y)); vec3 lamp=t<.4?vec3(.86,.93,1.):t<.75?vec3(1.,.90,.74):vec3(1.,.80,.55);
  // near enough to see in: the ray goes on to the ceiling and its lamps, the floor or the back wall
  float seen=1., near=smoothstep(.35,.1,px);
  if(near>0.){ float into=max(dot(D,-N),.05), back=6./into, top=s.x-.35-h, up=D.y>0.?max(top,0.)/max(D.y,1e-3):1e4, down=D.y<0.?h/max(-D.y,1e-3):1e4, k=min(back,min(up,down)), deep=k*into;
    float hit=up<=min(back,down)?mix(.75,2.,step(.62,fract(deep/2.4))):down<back?.42:.78+.3*smoothstep(0.,s.x,h+D.y*k);
    seen=mix(1.,hit*(1.-.05*deep),near); }
  // too far for rooms, a storey is lit by its share; too far for storeys, the wall is
  float rooms=smoothstep(w*1.1,w*.5,px), rows=smoothstep(s.x*1.2,s.x*.6,px); float L=mix(share*.6,mix(fill,on,rooms)*dim*seen,rows);
  return mix(vec3(.95,.90,.79),lamp,rows)*L; }
`;
