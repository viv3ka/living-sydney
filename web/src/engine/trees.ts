import * as THREE from 'three';
import { COMMON_FRAG, COMMON_VERT, U } from './env.ts';
import { BLOSSOM, SPECIES } from './species.ts';

/**
 * A mesh's corners welded. three's icosahedron repeats each corner in every face that meets there, bit for bit, so an index over
 * the distinct corners draws the same triangles, while the vertex shader runs once a corner: 42 times for the near crown, not
 * 240, and 12 for the far one, not 60. Every per-vertex value here comes from the position, so nothing drawn changes.
 */
function weld(p: THREE.BufferAttribute | THREE.InterleavedBufferAttribute, out: number[] = [], index: number[] = []) {
  const seen = new Map<string, number>(), base = out.length / 3;
  for (let i = 0; i < p.count; i++) { const x = p.getX(i), y = p.getY(i), z = p.getZ(i), k = `${x},${y},${z}`; let j = seen.get(k); if (j === undefined) { j = out.length / 3 - base; seen.set(k, j); out.push(x, y, z); } index.push(base + j); }
  return { pos: out, index };
}
/** Vertices of the crown in the near tree (an icosahedron of detail 1, welded); the trunk's follow. The far tree is a crown alone. */
const CROWN_N = weld(new THREE.IcosahedronGeometry(1, 1).getAttribute('position')).pos.length / 3;
// row 0 of `kind` is Boston's tree, drawn as it always was on the global uLeaf/uAutumn/uSpring; any other row is a trait row
// (species.ts), read from uTraits: its leaf, flowers, bark, form and autumn
const glf = (v: number) => v.toFixed(3);   // a number as a GLSL float
const V_BODY = /* glsl */ `
attribute vec4 inst; attribute vec2 kind; varying vec3 vW; varying vec3 vN; varying float vR; varying float vY; varying vec3 vLp; uniform float uKeep,uLeaf;
varying vec4 vCrown; varying vec4 vFlower; varying vec3 vBark; varying vec3 vSty; uniform highp sampler2D uTraits;
float hh(vec3 p){return fract(sin(dot(p,vec3(12.9898,78.233,37.719)))*43758.5453);}
void main(){
  vec4 I=inst*32767.; float r=hh(I.xyz*.01); float H=I.w*.1; vec3 p=position; float rad=min(H*(.30+.14*r),6.4); vR=r; vY=position.y; int row=int(kind.x*65535.+.5); bool trunk=false;
  if(row==0){
    bool con=r>.86; if(!con) rad*=mix(.84,1.,uLeaf); vCrown=vec4(0.,0.,0.,con?1.:uLeaf); vFlower=vec4(0.); vBark=vec3(0.); vSty=vec3(1.,0.,0.);
    if(con){ float t=clamp((p.y-.12)/.88,0.,1.); p.xz*=mix(1.25,.18,t)*.62; rad*=.85; H*=1.08; }
    else { float w=.82+.36*hh(position*3.1+I.xyz*.01); p.xz*=w; p.y*=.92+.16*hh(position+I.zxy*.013); }
  } else {
    vec4 c0=texelFetch(uTraits,ivec2(0,row),0), c1=texelFetch(uTraits,ivec2(1,row),0), c2=texelFetch(uTraits,ivec2(2,row),0), f=texelFetch(uTraits,ivec2(3,row),0), c4=texelFetch(uTraits,ivec2(4,row),0);
    ${'' /* each tree turns, drops and flowers a little before or after its fellows */}
    float d=fract(r*5.1)-.5, leaf=clamp(c0.a+d*.3*(1.-abs(c0.a*2.-1.)),0.,1.), fl=c1.a*mix(.55,1.,fract(r*7.3)), au=clamp(c4.a*(1.+d*.6)+d*.25*c4.a,0.,1.);
    float sty=c2.a; bool mass=mod(f.w,2.)>.5, semi=f.w>1.5; trunk=gl_VertexID>=${CROWN_N};
    ${'' /* vFlower.a: how much blossom, positive if it colours the whole crown (a bare jacaranda in flower keeps its crown) */}
    vCrown=vec4(mix(c0.rgb,c4.rgb,au),max(leaf,mass?fl*.85:0.)); vFlower=vec4(c1.rgb,mass?fl:-fl); vBark=c2.rgb; vSty=vec3(semi?-1.:0.,sty,trunk?1.:0.);
    float cw=kind.y*655.35, wid=f.x, base=f.y; if(cw>0.) rad=cw*.5/.96; else rad*=wid; rad=clamp(rad,.3,18.)*mix(.86,1.,vCrown.a);
    if(trunk){ if(p.y>0.) p.y*=(base+.1)/.27; if(sty>3.5&&sty<4.5) p.xz*=.5; }
    else {
      float t=clamp((p.y-.16)/.84,0.,1.), w=.82+.36*hh(position*3.1+I.xyz*.01);
      if(sty>.5&&sty<1.5) w*=.74+.5*hh(floor(position*2.6)+I.xyz*.013);
      if(sty>2.5&&sty<3.5) w*=.7+.3*smoothstep(.3,.7,fract(t*4.+.25));
      if(sty>3.5&&sty<4.5) w*=.55+.6*step(.5,fract(atan(p.z,p.x)*1.27+r*3.));
      p.xz*=w*max(.1,1.-f.z*(t-.5)*1.6); p.y=base+t*(1.-base)*(.92+.16*hh(position+I.zxy*.013));
      if(sty>1.5&&sty<2.5) p.y-=.3*dot(p.xz,p.xz)*(1.-t*.6);
    }
  }
  float a=r*40.; p.xz=mat2(cos(a),-sin(a),sin(a),cos(a))*p.xz; vec3 q=vec3(p.x*rad,p.y*H,p.z*rad); q.x+=sin(uTime*1.3+I.x*.02+I.z*.013)*.02*H*p.y*p.y; vLp=position;
  if(hh(I.zyx*.017)>uKeep) q*=0.;
  vec4 w=modelMatrix*vec4(I.xyz*.0625+q,1.); vW=w.xyz; vN=trunk?normalize(vec3(p.x,0.,p.z)):normalize(vec3(p.x/max(rad*.4,.1),(position.y-.55)*1.6,p.z/max(rad*.4,.1)));
  gl_Position=projectionMatrix*viewMatrix*w; }`;
const FRAG = COMMON_FRAG + /* glsl */ `
uniform float uA2C; varying vec3 vW; varying vec3 vN; varying float vR; varying float vY; varying vec3 vLp; varying vec4 vCrown; varying vec4 vFlower; varying vec3 vBark; varying vec3 vSty;
float l3(vec3 i){ return h21(i.xy+vec2(i.z*7.31,i.z*3.17)); }
const vec3 FLECK=vec3(16.,26.,16.);   ${'' /* the cells of the blossom's dots on a crown that is not a mass, across, up and across */}
float vn(vec3 p){ vec3 i=floor(p), f=fract(p); f=f*f*(3.-2.*f);
  return mix(mix(mix(l3(i),l3(i+vec3(1,0,0)),f.x),mix(l3(i+vec3(0,1,0)),l3(i+vec3(1,1,0)),f.x),f.y),mix(mix(l3(i+vec3(0,0,1)),l3(i+vec3(1,0,1)),f.x),mix(l3(i+vec3(0,1,1)),l3(i+vec3(1,1,1)),f.x),f.y),f.z); }
void main(){
  bool old=vSty.x>.5, semi=vSty.x<-.5, con=old&&vR>.86, trunk=vSty.z>.5; float r2=fract(vR*13.7), r3=fract(vR*31.3); vec3 N=normalize(vN); float bare=trunk?0.:1.-vCrown.a;
  float alpha=1., px=length(dFdx(vW)), limbs=0.;
  ${'' /* how many cells of the blossom's dots a pixel spans, taken here, where every fragment of a quad takes the same path */}
  float cpp=max(length(dFdx(vLp)*FLECK),length(dFdy(vLp)*FLECK));
  ${'' /* a gum's crown is open: clumps of leaves with sky between them, near enough to see */}
  if(!old&&!trunk&&vSty.y>.5&&vSty.y<1.5&&px<.15){ vec2 cc=vLp.xz*3.4+vLp.y*2.1, fc=fract(cc)-.5; if(h21(floor(cc)+vR*91.)<.16&&dot(fc,fc)<.06*(1.-px*6.6)) discard; }
  if(bare>.02&&semi){
    ${'' /* a semi-deciduous crown thinned (SEMI_THIN in species.ts): round gaps where clumps of leaves have gone, sky between those
          left up close, and from afar a crown as much lighter. The leaves left keep their colour */}
    vec3 sp=vLp*vec3(3.6,5.,3.6)+vR*17.; float n=.62*vn(sp)+.38*vn(sp*2.4+3.1), gap=smoothstep(-.03,.03,.27+.46*bare-n);
    float ang=atan(vLp.x,vLp.z), l1=abs(fract(ang*3.5+vR*9.)-.5), limb=smoothstep(.17,.06,l1)*step(vLp.y,.62+.6*h11(floor(ang*3.5+vR*9.)+vR*31.));
    float far=smoothstep(.06,.3,px); limbs=gap*limb*(1.-far);
    alpha=mix(1.-gap*(1.-limb*.9),1.-bare*.8,far);
    if(alpha<.1||(uA2C<.5&&alpha<fract(52.9829*fract(dot(gl_FragCoord.xy,vec2(.06711056,.00583715)))))) discard;
  } else if(bare>.02){
    ${'' /* winter: limbs and twigs up close, a faint haze of branches from afar */}
    float ang=atan(vLp.x,vLp.z), crown=smoothstep(.14,.36,vLp.y);
    float l1=abs(fract(ang*3.5+vR*9.)-.5), reach=.62+.6*h11(floor(ang*3.5+vR*9.)+vR*31.);
    float limb=smoothstep(.17,.06,l1)*step(vLp.y,reach), l2=abs(fract(ang*9.3+vR*3.+vLp.y*1.7)-.5), twig=smoothstep(.22,.08,l2)*.55*smoothstep(.3,.62,vLp.y);
    float a=mix(max(limb,twig)*.9+.05,.2,smoothstep(.05,.28,px)); alpha=mix(1.,a,bare*crown);
    if(alpha<.1||(uA2C<.5&&alpha<fract(52.9829*fract(dot(gl_FragCoord.xy,vec2(.06711056,.00583715)))))) discard;
  }
  vec3 g;
  if(old){
    g=mix(vec3(.115,.170,.070),vec3(.185,.225,.095),r2); if(con) g=mix(vec3(.060,.112,.072),vec3(.092,.140,.084),r2);
    vec3 fall=r3<.28?vec3(.62,.20,.07):r3<.55?vec3(.70,.40,.08):r3<.78?vec3(.66,.52,.12):vec3(.42,.30,.12); vec3 spr=mix(vec3(.42,.50,.20),vec3(.82,.55,.60),step(.9,r3));
    if(!con){ g=mix(g,fall,uAutumn*smoothstep(0.,.35,uAutumn+.35-r2*.5)); g=mix(g,spr,uSpring*.6); g=mix(g,mix(vec3(.20,.17,.15),vec3(.27,.23,.20),r2),bare); }
  } else if(trunk) g=vBark*(.9+.2*r2);
  else {
    g=vCrown.rgb*(.86+.28*r2);
    ${'' /* blossom in clusters over the crown, which from afar blend into one colour: the whole crown's for a mass of blossom,
          a faint tint for any other (BLOSSOM in species.ts), whose flecks are finer */}
    float fl=abs(vFlower.a); bool mass=vFlower.a>0.;
    if(fl>.01&&mass){
      float nr=fl*${glf(BLOSSOM.mass.near)}, fr=fl*${glf(BLOSSOM.mass.far)}, on=step(h21(floor(vLp.xy*13.+vLp.z*7.)+vR*53.),nr);
      g=mix(g,vFlower.rgb,mix(on*.92,fr,smoothstep(.04,.2,px)));
    } else if(fl>.01){
      ${'' /* any other: round dots, one in some of the cells of a 3D grid, so that they stay round on every face of the crown. From
            afar the crown moves BLOSSOM.some.far of the way toward the flower's colour as the eye sees it, which is taken in
            display values: the same share of light from a pale flower over a dark crown reads twice as strong. The light that
            tint adds is k of the flower's; as the dots shrink toward a pixel, fewer are drawn, until theirs is k too, and the
            tint takes over from them. So the crown never reads paler in the middle distance than from afar, nor from afar than
            its dots up close. */}
      vec3 d=vFlower.rgb-g, far=pow(mix(pow(g,vec3(.4545)),pow(vFlower.rgb,vec3(.4545)),fl*${glf(BLOSSOM.some.far)}),vec3(2.2));
      float p0=fl*${glf(BLOSSOM.some.near)}*3., k=clamp(dot(far-g,d)/max(dot(d,d),1e-6),0.,p0*${glf(BLOSSOM.dot)});
      vec3 c3=vLp*FLECK, ci=floor(c3), cf=fract(c3)-.5;
      float on=step(h21(ci.xy+ci.z*7.13+vR*53.),mix(p0,k/${glf(BLOSSOM.dot)},smoothstep(.25,.75,cpp)))*step(dot(cf,cf),.14);
      g=mix(mix(g,vFlower.rgb,on*.92),mix(g,vFlower.rgb,k),smoothstep(.6,1.2,cpp));
    }
    if(!semi) g=mix(g,vBark*mix(.55,.75,r2),bare*(1.-(mass?fl:0.))); else g=mix(g,vBark*mix(.55,.75,r2),limbs);
  }
  float ao=mix(.42,1.,smoothstep(.05,.85,vY)); vec3 alb=mix(g,vec3(.86,.89,.93),uSnow*smoothstep(.1,.8,N.y)*(con?.75:.5)); alb*=.9+.2*h21(floor(vLp.xy*9.)+vR*77.);
  vec3 c=lit(alb,N,vW,ao); float back=pow(max(dot(normalize(vW-cameraPosition),uSunDir),0.),3.); c+=g*uSunCol*back*.35*(1.-bare);
  c+=vec3(1.,.72,.42)*alb*uLamps*.10*(1.-vY);
  if(uXray>.01) c=mix(c,c*.25,uXray);
  gl_FragColor=vec4(fog(c,vW,cameraPosition),alpha);
}`;
export const treeUniforms = { uKeep: { value: 1 }, uA2C: { value: 1 }, uTraits: SPECIES.uniform };
export const treeMaterial = new THREE.ShaderMaterial({ uniforms: { ...U, ...treeUniforms }, vertexShader: COMMON_VERT + V_BODY, fragmentShader: FRAG, alphaToCoverage: true });
export const treeDepth = new THREE.ShaderMaterial({
  uniforms: { ...U, ...treeUniforms }, vertexShader: COMMON_VERT + V_BODY,
  fragmentShader: 'precision highp float; varying vec3 vLp; varying vec4 vCrown; varying vec3 vSty; void main(){ if(vSty.z<.5&&vLp.y>.2&&fract(52.9829*fract(dot(gl_FragCoord.xy,vec2(.06711056,.00583715))))<(1.-vCrown.a)*.72) discard; }', colorWrite: false,
});
/** The tree's mesh, indexed (weld, above): a tile's trees share its position and index, and swap both between near and far. */
export function treeGeometry(detail: number): THREE.BufferGeometry {
  const g = new THREE.IcosahedronGeometry(detail ? 0.62 : 0.68, detail), p = g.getAttribute('position') as THREE.BufferAttribute;
  for (let i = 0; i < p.count; i++) { const y = p.getY(i); p.setXYZ(i, p.getX(i) * 1.55, 0.58 + y * 0.68, p.getZ(i) * 1.55); }
  const w = weld(p);
  if (detail) { const t = new THREE.CylinderGeometry(0.07, 0.11, 0.34, 5, 1, true).toNonIndexed(); t.translate(0, 0.1, 0); weld(t.getAttribute('position'), w.pos, w.index); }
  const r = new THREE.BufferGeometry(); r.setAttribute('position', new THREE.Float32BufferAttribute(w.pos, 3)); r.setIndex(w.index); return r;
}

export const lampMaterial = new THREE.ShaderMaterial({
  uniforms: { ...U }, transparent: true, depthWrite: false, blending: THREE.AdditiveBlending,
  vertexShader: COMMON_VERT + `uniform float uPx; varying float vA; void main(){ vec4 w=modelMatrix*vec4(position.xyz,1.); w.y+=7.5; vec4 mv=viewMatrix*w; gl_Position=projectionMatrix*mv; float s=2.4/(uPx*-mv.z); gl_PointSize=clamp(s,1.6,22.); vA=min(1.,s/1.6); }`,
  fragmentShader: `precision highp float; uniform float uLamps; varying float vA; void main(){ vec2 p=gl_PointCoord*2.-1.; float d=dot(p,p); if(d>1.) discard; gl_FragColor=vec4(vec3(1.,.70,.40)*(exp(-d*5.)*1.2+exp(-d*28.)*3.2)*uLamps*vA,1.); }`,
});
