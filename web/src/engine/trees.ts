import * as THREE from 'three';
import { COMMON_FRAG, COMMON_VERT, U } from './env.ts';
import { BALL, BLOSSOM, FORM_KEYS, FORMS, SHEEN_SKY, SPECIES, type Form } from './species.ts';

/** The parts of a tree's mesh, by the number each vertex carries in its `part` attribute: the trunk, three limbs, four clumps
 *  of foliage up close, and the same four clumps from afar, each a disc facing the eye (FAR + j). */
const LIMB = 1, CLUMP = 4, FAR = 8;
// row 0 of `kind` is Boston's tree, drawn as it always was on the global uLeaf/uAutumn/uSpring; any other row is a trait row
// (species.ts), read from uTraits: its leaf, flowers, bark, form and autumn
const glf = (v: number) => v.toFixed(3);   // a number as a GLSL float
const vec4s = (name: string, f: (x: Form) => number[]) => `const vec4 ${name}[${FORM_KEYS.length}]=vec4[${FORM_KEYS.length}](${FORM_KEYS.map((k) => `vec4(${f(k === 'ball' ? BALL : FORMS[k]).map(glf).join(',')})`).join(',')});`;
const FORM_GLSL = [
  vec4s('FA', (x) => [x.fork, x.base, x.trunk, x.limbs]), vec4s('FB', (x) => [...x.reach, ...x.rise]),
  vec4s('FC', (x) => [...x.size, x.flat, x.stack]), vec4s('FD', (x) => [x.droop, x.star, x.point, x.holes]),
].join('\n');
const V_BODY = /* glsl */ `
attribute vec4 inst; attribute vec2 kind; attribute float part; varying vec3 vW; varying vec3 vN; varying float vR; varying float vY; varying vec3 vLp; uniform float uKeep,uLeaf;
varying vec4 vCrown; varying vec4 vFlower; varying vec3 vBark; varying vec3 vSty; varying vec4 vImp; uniform highp sampler2D uTraits;
${FORM_GLSL}
float hh(vec3 p){return fract(sin(dot(p,vec3(12.9898,78.233,37.719)))*43758.5453);}
${'' /* the way to the eye: from a perspective camera the line to it, from an orthographic one (the sun's, for shadows) its axis */}
vec3 eye(vec3 wp){ return isOrthographic?normalize(vec3(viewMatrix[0][2],viewMatrix[1][2],viewMatrix[2][2])):normalize(cameraPosition-wp); }
${'' /* clump j's centre and horizontal radius in metres, and its height (e, up and down from the centre) and where in the band it
      stands (k): three at the ends of the limbs, a third of a turn apart, and one at the top near the trunk; or, for a stacked
      form, piled up the trunk in that order, the first size lowest */}
vec4 clump(int j, vec4 B, vec4 C, float r, vec3 I, float R, float b0, float band, out float e, out float k){
  float fj=float(j), h1=hh(I*.01+fj*1.73), h2=hh(I.zxy*.013+fj*2.9), h3=hh(I.yzx*.017+fj*4.1), ord=fj/3., th, rho;
  if(j<3){ th=fj/3.+(h1-.5)*.16; rho=mix(B.x,B.y,h2); k=mix(B.z,B.w,h3); } else { th=.17+h1*.1; rho=B.x*.35; k=1.; }
  k=mix(k,ord,C.w); float s=mix(C.x,C.y,mix(h3,ord,C.w))*R*(j==3?1.08:1.); e=min(C.z*s,band*.5);
  float a=(th+r)*6.2832; return vec4(cos(a)*rho*R,b0+e+k*max(band-2.*e,0.),sin(a)*rho*R,s); }
void main(){
  vec4 I=inst*32767.; float r=hh(I.xyz*.01); float H=I.w*.1; float rad=min(H*(.30+.14*r),6.4); vR=r; int row=int(kind.x*65535.+.5), pt=int(part+.5), sty; bool wood=pt<${CLUMP};
  float sheen=0., wid=1.;
  if(row==0){
    bool con=r>.86; if(!con) rad*=mix(.84,1.,uLeaf); vCrown=vec4(0.,0.,0.,con?1.:uLeaf); vFlower=vec4(0.); vBark=vec3(0.); vSty=vec3(1.,0.,wood?1.:0.);
    if(con){ rad*=.85; H*=1.08; } sty=con?${FORM_KEYS.indexOf('conical')}:${FORM_KEYS.indexOf('ball')};
  } else {
    vec4 c0=texelFetch(uTraits,ivec2(0,row),0), c1=texelFetch(uTraits,ivec2(1,row),0), c2=texelFetch(uTraits,ivec2(2,row),0), f=texelFetch(uTraits,ivec2(3,row),0), c4=texelFetch(uTraits,ivec2(4,row),0);
    ${'' /* each tree turns, drops and flowers a little before or after its fellows */}
    float d=fract(r*5.1)-.5, leaf=clamp(c0.a+d*.3*(1.-abs(c0.a*2.-1.)),0.,1.), fl=c1.a*mix(.55,1.,fract(r*7.3)), au=clamp(c4.a*(1.+d*.6)+d*.25*c4.a,0.,1.);
    bool mass=mod(f.w,2.)>.5, semi=f.w>1.5; sty=int(c2.a+.5); sheen=f.y; wid=f.x;
    ${'' /* vFlower.a: how much blossom, positive if it colours the whole crown (a bare jacaranda in flower keeps its crown) */}
    vCrown=vec4(mix(c0.rgb,c4.rgb,au),max(leaf,mass?fl*.85:0.)); vFlower=vec4(c1.rgb,mass?fl:-fl); vBark=c2.rgb; vSty=vec3(semi?-1.:0.,0.,wood?1.:0.);
    float cw=kind.y*655.35; if(cw>0.) rad=cw*.5/.96; else rad*=f.x; rad=clamp(rad,.3,18.)*mix(.86,1.,vCrown.a);
  }
  vec4 A=FA[sty], B=FB[sty], C=FC[sty], D=FD[sty]; vSty.y=D.w;
  float R=rad*.96, fork=A.x*H, b0=A.y*H, e, k, tw=clamp(A.z*R,.07,1.2);
  if(C.w<.5&&D.y<.5&&A.y>0.){
    ${'' /* a broadleaf's crown: lower and fuller on a young tree, so that a young gum is not a disc on a stick, and no deeper
          than about its width (the less, the broader its form), so that a tall narrow gum carries its clumps at the top of
          a bare trunk rather than strung down it, and a spreading crown is broader than it is deep */}
    float sc=mix(.55,1.,smoothstep(5.,15.,H)), y=1.-smoothstep(6.,16.,H), d; fork*=sc; b0*=sc; C.xy*=1.+.22*y; C.z*=1.+.2*y;
    d=max(H-1.9*R/wid-b0,0.); fork+=d; b0+=d; }
  float band=max(H-b0,.5);
  vec3 base=I.xyz*.0625, q, N, cc=vec3(0.,b0+band*.5,0.), cr=vec3(R,band*.5+.01,R); vec3 P=position; vImp=vec4(0.,0.,0.,sheen); vY=1.;
  if(wood){
    ${'' /* the trunk and limbs: strips that turn to face the eye, so a few vertices draw them whole from any side. A limb runs from
          the fork to its clump's centre, inside the clump; a form whose limbs do not show draws them as nothing at the fork */}
    vec3 a0=vec3(0.,-.3,0.), a1=vec3(0.,fork,0.); float w0=tw, w1=tw*.7;
    if(pt>=${LIMB}){ vec4 c=clump(pt-${LIMB},B,C,r,I.xyz,R,b0,band,e,k); a0=a1; a1=c.xyz; w0=tw*.7*.62*A.w; w1=0.; }
    ${'' /* from afar the trunk is one triangle as wide at its foot as up close and twice as tall, its tip in the crown where the
          limbs would be */}
    else if(P.y>1.5) a1.y=min(fork*2.+.3,max(fork,H*.92))*.5-.15;
    vec3 a=mix(a0,a1,P.y), ax=normalize(a1-a0+vec3(0.,1e-4,0.)), v=eye((modelMatrix*vec4(base+a,1.)).xyz), sd=cross(ax,v);
    sd=dot(sd,sd)>1e-6?normalize(sd):vec3(1.,0.,0.); vec3 vp=v-ax*dot(v,ax); vp=dot(vp,vp)>1e-6?normalize(vp):sd;
    q=a+sd*mix(w0,w1,P.y)*P.x; N=normalize(vp+sd*P.x*.9); vY=pt>=${LIMB}?.35:.3*P.y;
  } else {
    vec4 c=clump(pt-(pt>=${FAR}?${FAR}:${CLUMP}),B,C,r,I.xyz,R,b0,band,e,k); float s=c.w; vY=mix(.8,1.,k);
    vec3 nc=normalize((c.xyz-cc)/cr);
    if(pt>=${FAR}){
      ${'' /* from afar a clump is a disc of the same size, facing the eye; the fragment shader rounds it and lights it as a ball */}
      vec3 v=eye((modelMatrix*vec4(base+c.xyz,1.)).xyz), rt=normalize(vec3(viewMatrix[0][0],viewMatrix[1][0],viewMatrix[2][0])), up=normalize(vec3(viewMatrix[0][1],viewMatrix[1][1],viewMatrix[2][1]));
      float he=e*(.85+.5*D.x), ah=s*.9, ab=sqrt(he*he*(1.-v.y*v.y)+ah*ah*v.y*v.y);
      q=c.xyz+vec3(0.,e*.15-D.x*e*mix(1.05,.4,D.y),0.)+rt*P.x*ah+up*P.y*ab; N=nc; vImp.xyz=vec3(P.xy,1.);
    } else {
      ${'' /* up close a clump is an icosahedron, its corners jittered; a weeping clump hangs, a low cap over sides that fall to a ragged hem, and a palm's is five fronds, the
            upper corners drawn out to their tips, each tip down or up as it falls, and the lower corners drawn in */}
      float ring=length(P.xz)*1.118, jr=.82+.36*hh(P*3.1+I.xyz*.01+float(pt)*.7), up=step(.2,P.y)*ring;
      float wd=D.x*(1.-D.y), rr=mix(1.,mix(.3,1.25,up),D.y)*jr, yy=P.y>0.?P.y*e*(1.+D.z*(pt==${CLUMP + 3}?2.2:.6))*mix(1.,.6,D.y)*(1.-.55*wd)
        :P.y*e*(.75+D.x*1.1*D.y)-wd*e*(1.5*min(-P.y*2.2,1.)+.6*(hh(P*7.3+I.xyz*.01+float(pt))-.5));
      yy-=ring*D.x*mix(e*.45,up*s*mix(.9,-.3,hh(P*5.7+I.zxy*.013+float(pt)*1.3)),D.y);
      float ph=(hh(I.xyz*.019+float(pt)*5.3)+r)*6.2832; vec2 xz=mat2(cos(ph),-sin(ph),sin(ph),cos(ph))*(P.xz*rr*s);
      vec3 o=vec3(xz.x,yy,xz.y); q=c.xyz+o; N=normalize(normalize(o/vec3(s*s,max(e*e,.01),s*s))+.7*nc); vY*=clamp(.28+.72*(P.y*.5+.5),0.,1.);
    }
  }
  q.x+=sin(uTime*1.3+I.x*.02+I.z*.013)*.02*H*(q.y/H)*(q.y/H); vLp=vec3(q.x/rad,q.y/H,q.z/rad);
  if(hh(I.zyx*.017)>uKeep) q*=0.;
  vec4 w=modelMatrix*vec4(base+q,1.); vW=w.xyz; vN=N;
  gl_Position=projectionMatrix*viewMatrix*w; }`;
const FRAG = COMMON_FRAG + /* glsl */ `
uniform float uA2C; varying vec3 vW; varying vec3 vN; varying float vR; varying float vY; varying vec3 vLp; varying vec4 vCrown; varying vec4 vFlower; varying vec3 vBark; varying vec3 vSty; varying vec4 vImp;
float l3(vec3 i){ return h21(i.xy+vec2(i.z*7.31,i.z*3.17)); }
const vec3 FLECK=vec3(16.,26.,16.);   ${'' /* the cells of the blossom's dots on a crown that is not a mass, across, up and across */}
float vn(vec3 p){ vec3 i=floor(p), f=fract(p); f=f*f*(3.-2.*f);
  return mix(mix(mix(l3(i),l3(i+vec3(1,0,0)),f.x),mix(l3(i+vec3(0,1,0)),l3(i+vec3(1,1,0)),f.x),f.y),mix(mix(l3(i+vec3(0,0,1)),l3(i+vec3(1,0,1)),f.x),mix(l3(i+vec3(0,1,1)),l3(i+vec3(1,1,1)),f.x),f.y),f.z); }
${'' /* lit() (env.ts), with a eucalypt's sheen (sh, species.ts hasSheen): its leaves hang edge-on, so the sun lights the crown's
      sunny side less and more evenly, and their wax gives back the sky, the more where the crown turns from the eye */}
vec3 litTree(vec3 alb, vec3 N, vec3 wp, float ao, float sh){
  float ndl=max(dot(N,uSunDir),0.), s=ndl>0.?shadowAt(wp,N)*cloudShadow(wp):0.;
  vec3 amb=mix(uGndCol,uSkyCol,N.y*.5+.5), moon=vec3(.10,.14,.24)*uMoon*max(dot(N,uMoonDir),0.);
  float f=1.-max(dot(N,normalize(cameraPosition-wp)),0.);
  return alb*(uSunCol*mix(ndl,.25+.5*ndl,sh)*s+(amb+moon)*ao+uFlash*vec3(1.6,1.7,2.1))+uSkyCol*sh*${glf(SHEEN_SKY)}*(.35+.65*f*f)*ao;
}
void main(){
  bool old=vSty.x>.5, semi=vSty.x<-.5, con=old&&vR>.86, trunk=vSty.z>.5; float r2=fract(vR*13.7), r3=fract(vR*31.3); vec3 N=normalize(vN); float bare=trunk?0.:1.-vCrown.a;
  float alpha=1., px=length(dFdx(vW)), limbs=0., y01=vY, dd=dot(vImp.xy,vImp.xy), fw=max(fwidth(dd),1e-4); bool imp=vImp.z>.5;
  ${'' /* a clump from afar: a disc, lit as a ball */}
  if(imp){ if(dd>1.) discard; alpha=clamp((1.-dd)/(fw*1.5),0.,1.);
    vec3 rt=vec3(viewMatrix[0][0],viewMatrix[1][0],viewMatrix[2][0]), up=vec3(viewMatrix[0][1],viewMatrix[1][1],viewMatrix[2][1]), v=isOrthographic?vec3(viewMatrix[0][2],viewMatrix[1][2],viewMatrix[2][2]):normalize(cameraPosition-vW);
    N=normalize(normalize(rt*vImp.x+up*vImp.y+v*sqrt(1.-dd))+.7*N); y01*=clamp(.28+.72*(vImp.y*.5+.5),0.,1.); }
  ${'' /* how many cells of the blossom's dots a pixel spans, taken here, where every fragment of a quad takes the same path */}
  float cpp=max(length(dFdx(vLp)*FLECK),length(dFdy(vLp)*FLECK));
  ${'' /* a gum's crown is open: clumps of leaves with sky between them, near enough to see */}
  if(!old&&!trunk&&!imp&&vSty.y>.5&&px<.15){ vec2 cc=vLp.xz*3.4+vLp.y*2.1, fc=fract(cc)-.5; if(h21(floor(cc)+vR*91.)<.16&&dot(fc,fc)<.06*(1.-px*6.6)) discard; }
  if(bare>.02&&semi){
    ${'' /* a semi-deciduous crown thinned (SEMI_THIN in species.ts): round gaps where clumps of leaves have gone, sky between those
          left up close, and from afar a crown as much lighter. The leaves left keep their colour */}
    vec3 sp=vLp*vec3(3.6,5.,3.6)+vR*17.; float n=.62*vn(sp)+.38*vn(sp*2.4+3.1), gap=smoothstep(-.03,.03,.27+.46*bare-n);
    float ang=atan(vLp.x,vLp.z), l1=abs(fract(ang*3.5+vR*9.)-.5), limb=smoothstep(.17,.06,l1)*step(vLp.y,.62+.6*h11(floor(ang*3.5+vR*9.)+vR*31.));
    float far=smoothstep(.06,.3,px); limbs=gap*limb*(1.-far);
    alpha*=mix(1.-gap*(1.-limb*.9),1.-bare*.8,far);
    if(alpha<.1||(uA2C<.5&&alpha<fract(52.9829*fract(dot(gl_FragCoord.xy,vec2(.06711056,.00583715)))))) discard;
  } else if(bare>.02){
    ${'' /* winter: limbs and twigs up close, a faint haze of branches from afar */}
    float ang=atan(vLp.x,vLp.z), crown=smoothstep(.14,.36,vLp.y);
    float l1=abs(fract(ang*3.5+vR*9.)-.5), reach=.62+.6*h11(floor(ang*3.5+vR*9.)+vR*31.);
    float limb=smoothstep(.17,.06,l1)*step(vLp.y,reach), l2=abs(fract(ang*9.3+vR*3.+vLp.y*1.7)-.5), twig=smoothstep(.22,.08,l2)*.55*smoothstep(.3,.62,vLp.y);
    float a=mix(max(limb,twig)*.9+.05,.2,smoothstep(.05,.28,px)); alpha*=mix(1.,a,bare*crown);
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
  float ao=mix(.42,1.,smoothstep(.05,.85,y01)), sh=trunk?0.:vImp.w; vec3 alb=mix(g,vec3(.86,.89,.93),uSnow*smoothstep(.1,.8,N.y)*(con?.75:.5)); alb*=.9+.2*h21(floor(vLp.xy*9.)+vR*77.);
  vec3 c=litTree(alb,N,vW,ao,sh); float back=pow(max(dot(normalize(vW-cameraPosition),uSunDir),0.),3.); c+=g*uSunCol*back*.35*(1.-bare)*(1.-.75*sh);
  c+=vec3(1.,.72,.42)*alb*uLamps*.10*(1.-y01);
  if(uXray>.01) c=mix(c,c*.25,uXray);
  gl_FragColor=vec4(fog(c,vW,cameraPosition),alpha);
}`;
export const treeUniforms = { uKeep: { value: 1 }, uA2C: { value: 1 }, uTraits: SPECIES.uniform };
export const treeMaterial = new THREE.ShaderMaterial({ uniforms: { ...U, ...treeUniforms }, vertexShader: COMMON_VERT + V_BODY, fragmentShader: FRAG, alphaToCoverage: true });
export const treeDepth = new THREE.ShaderMaterial({
  uniforms: { ...U, ...treeUniforms }, vertexShader: COMMON_VERT + V_BODY,
  fragmentShader: 'precision highp float; varying vec3 vLp; varying vec4 vCrown; varying vec3 vSty; varying vec4 vImp; void main(){ if(vImp.z>.5&&dot(vImp.xy,vImp.xy)>1.) discard; if(vSty.z<.5&&vLp.y>.2&&fract(52.9829*fract(dot(gl_FragCoord.xy,vec2(.06711056,.00583715))))<(1.-vCrown.a)*.72) discard; }', colorWrite: false,
});
/** An icosahedron standing on a corner: its top, two rings of five and its bottom, faces wound outward. */
function icosahedron(): { verts: number[][]; tris: number[][] } {
  const c = 1 / Math.sqrt(5), sn = 2 / Math.sqrt(5), verts = [[0, 1, 0]], tris: number[][] = [];
  for (let k = 0; k < 5; k++) verts.push([Math.cos((k * 2 * Math.PI) / 5) * sn, c, Math.sin((k * 2 * Math.PI) / 5) * sn]);
  for (let k = 0; k < 5; k++) verts.push([Math.cos(((k + 0.5) * 2 * Math.PI) / 5) * sn, -c, Math.sin(((k + 0.5) * 2 * Math.PI) / 5) * sn]);
  verts.push([0, -1, 0]);
  for (let k = 0; k < 5; k++) { const u = 1 + k, u1 = 1 + ((k + 1) % 5), l = 6 + k, l1 = 6 + ((k + 1) % 5); tris.push([0, u, u1], [u, l, u1], [u1, l, l1], [11, l1, l]); }
  for (const t of tris) {   // outward: the face's normal points away from the centre
    const [a, b, d] = t.map((i) => verts[i]), e1 = b.map((v, i) => v - a[i]), e2 = d.map((v, i) => v - a[i]);
    const n = [e1[1] * e2[2] - e1[2] * e2[1], e1[2] * e2[0] - e1[0] * e2[2], e1[0] * e2[1] - e1[1] * e2[0]];
    if (n[0] * (a[0] + b[0] + d[0]) + n[1] * (a[1] + b[1] + d[1]) + n[2] * (a[2] + b[2] + d[2]) < 0) [t[1], t[2]] = [t[2], t[1]];
  }
  return { verts, tris };
}
/**
 * A tree's mesh, which a tile's trees share; the vertex shader places each part by the tree's form. Up close (detail 1): the
 * trunk as a strip of four corners and three limbs of three, which turn to face the eye, and four clumps, each an icosahedron of
 * twelve, 61 vertices and 85 triangles in all. From afar (detail 0): the trunk as one triangle and the four clumps as four
 * triangles, each round in the fragment shader, 15 vertices. `part` says which part a vertex is of (LIMB, CLUMP and FAR above);
 * its position is where it sits in that part.
 */
export function treeGeometry(detail: number): THREE.BufferGeometry {
  const pos: number[] = [], part: number[] = [], index: number[] = [];
  const add = (p: number, verts: number[][], tris: number[][]) => { const b = pos.length / 3; for (const v of verts) { pos.push(...v); part.push(p); } for (const t of tris) index.push(...t.map((i) => i + b)); };
  if (detail) {
    add(0, [[-1, 0, 0], [1, 0, 0], [-1, 1, 0], [1, 1, 0]], [[0, 1, 3], [0, 3, 2]]);
    for (let i = 0; i < 3; i++) add(LIMB + i, [[-1, 0, 0], [1, 0, 0], [0, 1, 0]], [[0, 1, 2]]);
    const ico = icosahedron(); for (let j = 0; j < 4; j++) add(CLUMP + j, ico.verts, ico.tris);
  } else {
    add(0, [[-1, 0, 0], [1, 0, 0], [0, 2, 0]], [[0, 1, 2]]);
    for (let j = 0; j < 4; j++) add(FAR + j, [[-Math.sqrt(3), -1, 0], [Math.sqrt(3), -1, 0], [0, 2, 0]], [[0, 1, 2]]);
  }
  const r = new THREE.BufferGeometry(); r.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3)); r.setAttribute('part', new THREE.Float32BufferAttribute(part, 1)); r.setIndex(index); return r;
}

export const lampMaterial = new THREE.ShaderMaterial({
  uniforms: { ...U }, transparent: true, depthWrite: false, blending: THREE.AdditiveBlending,
  vertexShader: COMMON_VERT + `uniform float uPx; varying float vA; void main(){ vec4 w=modelMatrix*vec4(position.xyz,1.); w.y+=7.5; vec4 mv=viewMatrix*w; gl_Position=projectionMatrix*mv; float s=2.4/(uPx*-mv.z); gl_PointSize=clamp(s,1.6,22.); vA=min(1.,s/1.6); }`,
  fragmentShader: `precision highp float; uniform float uLamps; varying float vA; void main(){ vec2 p=gl_PointCoord*2.-1.; float d=dot(p,p); if(d>1.) discard; gl_FragColor=vec4(vec3(1.,.70,.40)*(exp(-d*5.)*1.2+exp(-d*28.)*3.2)*uLamps*vA,1.); }`,
});
