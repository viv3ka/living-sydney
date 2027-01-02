import { flag } from './flags.ts';
import { SHRINK_VERT } from './focus.ts';
import { ERA_U, TREE_ERA, TREE_WIDE, treeShare } from './era.ts';
import * as THREE from 'three';
import { COMMON_FRAG, COMMON_VERT, U } from './env.ts';
import { BALL, BLOSSOM, FORM_KEYS, FORMS, SHEEN_SKY, SKY_CAST, SPECIES, type Form } from './species.ts';
import { TREE_HASH_GLSL, VARIANTS, arborMeshes, arborTexture, coneOf, treeHash } from './arbor.ts';
import { SEL_DROP, SEL_FRAG, appendToMain, maskMaterial } from './select.ts';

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
/* what both levels share: the tree's height, crown and row, its colours and its form, read from its instance and its row of
      uTraits; the variant it is (arbor.ts) and that variant's crown fitted to it */
const HEAD = SHRINK_VERT + TREE_ERA + /* glsl */ `
attribute vec4 inst; attribute vec2 kind; attribute float part; varying vec3 vW; varying vec3 vN; varying float vR; varying float vY; varying vec3 vLp; uniform float uKeep,uLeaf;
varying vec4 vCrown; varying vec4 vFlower; varying vec3 vBark; varying vec3 vSty; varying vec4 vImp; float vFade; uniform highp sampler2D uTraits, uArbor; uniform vec3 uEye; uniform vec2 uNear;
${FORM_GLSL}
${TREE_HASH_GLSL}
float hh(vec3 p){return fract(sin(dot(p,vec3(12.9898,78.233,37.719)))*43758.5453);}
${'' /* the way to the eye: from a perspective camera the line to it, from an orthographic one (the sun's, for shadows) its axis */}
vec3 eye(vec3 wp){ return isOrthographic?normalize(vec3(viewMatrix[0][2],viewMatrix[1][2],viewMatrix[2][2])):normalize(cameraPosition-wp); }
${'' /* a height in the variant, 0 at its foot and 1 at its top, moved so that its fork f0 stands at f1 */}
float fitY(float y, float f0, float f1){ return f0<.01?y:(y<=f0?y*f1/f0:f1+(y-f0)*(1.-f1)/(1.-f0)); }
float r, H, rad, R, sheen, wid, f0, f1, base1, gr, grE, rot, tz, cy; int row, sty, vi; vec4 A, C, D; vec3 I;
void head(bool wood){
  I=floor(inst.xyz*32767.+.5); r=hh(I*.01); H=floor(inst.w*32767.+.5)*.1; rad=min(H*(.30+.14*r),6.4); vR=r; row=int(kind.x*65535.+.5); sheen=0.; wid=1.;
  uint th=treeHash(I);
  if(row==0){
    bool con=(th>>20u)%7u==0u; if(!con) rad*=mix(.84,1.,uLeaf); vCrown=vec4(0.,0.,0.,con?1.:uLeaf); vFlower=vec4(0.); vBark=vec3(0.); vSty=vec3(1.,0.,wood?1.:0.);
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
#ifdef ERA
  ${'' /* in another year: a smaller tree is a younger one, and takes the form this gives one of its height */}
  H*=tall; rad*=wide;
#endif
  A=FA[sty]; C=FC[sty]; D=FD[sty]; vSty.y=D.w; R=rad*.96; vi=sty*${VARIANTS}+int((th>>8u)%${VARIANTS}u); rot=float(th&1023u)/1024.*6.2832; tz=float((th>>12u)&255u)/256.;
  vec4 T=texelFetch(uArbor,ivec2(0,vi),0); f0=T.x; f1=f0; base1=T.y; gr=1.; grE=1.;
  if(C.w<.5&&D.y<.5&&f0>.01){
    ${'' /* a broadleaf's crown: lower and fuller on a young tree, so that a young gum is not a disc on a stick, and no deeper
          than about its width (the less, the broader its form), so that a tall narrow gum carries its crown at the top of a
          bare trunk rather than strung down it, and a spreading crown is broader than it is deep */}
    float y=1.-smoothstep(6.,16.,H), u=(T.y-f0)/(1.-f0), bt; f1=f0*mix(.55,1.,smoothstep(5.,15.,H)); gr=1.+.22*y; grE=1.+.2*y;
    bt=max(u+f1*(1.-u),1.-1.9*R/(wid*H)); if(1.-u>.05) f1=max(f1,(bt-u)/(1.-u)); f1=min(f1,.9); base1=u+f1*(1.-u);
  }
  ${'' /* metres to a unit of a clump's own height: midway (the geometric mean) between its width's, by which it would keep its
        shape however the tree is stretched, and the crown's, by which it would stretch with it. Stretched with the crown, a
        narrow tree's clumps are needles; kept to the width, they are flat discs strung up a tall crown */}
  float sc=H*(f0<.01?1.:(1.-f1)/(1.-f0)); cy=min(sqrt(T.w*R*sc),sc*1.3);
}
${'' /* the variant turned to the tree's own bearing, its heights fitted, stretched to the tree's height and crown */}
vec3 place(vec3 p){ vec2 xz=mat2(cos(rot),sin(rot),-sin(rot),cos(rot))*p.xz; return vec3(xz.x*R,fitY(p.y,f0,f1)*H,xz.y*R); }
${'' /* how far into the hand-over from the nearest trees drawn whole (uNear: the radius they reach, the band over which they
      give way) a tree stands, 0 within and 1 beyond, measured from the eye that chose them (uEye) */}
float fadeAt(vec3 wp){ return uNear.x>0.?smoothstep(uNear.x-uNear.y,uNear.x,length(wp-uEye)):1.; }
${'' /* whether piece j of the tree (its clump j and what leads to it, or 4, its trunk) is drawn whole: each piece gives way at
      its own point in the hand-over, so that a tree passes from one level to the other a piece at a time, never all at once */}
bool whole(float j){ return vFade<fract(tz+j*.618034); }
${'' /* the tree's sway in the wind, its thinning (uKeep), and where it is drawn */}
${'' /* and what stands before a building looked at by itself shrinks out of its way (focus.ts) */}
void finish(vec3 base, vec3 q, vec3 N){
  if(uAim.x>0.) q*=1.-shrunk((modelMatrix*vec4(base,1.)).xyz,H,R);
  q.x+=sin(uTime*1.3+I.x*.02+I.z*.013)*.02*H*(q.y/H)*(q.y/H); vLp=vec3(q.x/rad,q.y/H,q.z/rad);
  if(hh(I.zyx*.017)>uKeep) q*=0.;
  vec4 w=modelMatrix*vec4(base+q,1.); vW=w.xyz; vN=N;
  gl_Position=projectionMatrix*viewMatrix*w; }
`;
/* a tree not planted yet is put behind the eye, before anything is worked out for it */
const UNPLANTED = `
#ifdef ERA
  if(!grown()){ gl_Position=vec4(0.,0.,-2.,1.); return; }
#endif
`;
const V_BODY = HEAD + /* glsl */ `
${'' /* clump j of the four the variant's foliage gathers into (arbor.ts summary): its centre and radius across in metres, its
      half-height (e) and how high in the crown it stands (k) */}
vec4 clump(int j, out float e, out float k){
  vec4 a=texelFetch(uArbor,ivec2(1+j,vi),0); float ee=texelFetch(uArbor,ivec2(5+j,vi),0).x;
  ${'' /* (a weeping clump's hem is drawn below it, so its height, which already reaches down to the bells, is taken less) */}
  e=ee*cy*grE*mix(1.,.6,D.x); k=clamp((a.y-base1)/max(1.-base1,.05),0.,1.); return vec4(place(a.xyz),a.w*R*gr); }
void main(){${UNPLANTED}  int pt=int(part+.5); bool wood=pt<${CLUMP}; head(wood);
  float e, k, tw=max(texelFetch(uArbor,ivec2(0,vi),0).z*R,.07), fork=f1*H;
  vec3 base=I*.0625, q, N, cc=vec3(0.,(base1+1.)*.5*H,0.), cr=vec3(R,(1.-base1)*.5*H+.01,R); vec3 P=position; vImp=vec4(0.,0.,0.,sheen); vY=1.;
  vFade=fadeAt((modelMatrix*vec4(base,1.)).xyz);
  if(wood){
    ${'' /* the trunk and limbs: strips that turn to face the eye, so a few vertices draw them whole from any side. A limb runs from
          the fork to its clump's centre, inside the clump; a form whose limbs do not show draws them as nothing at the fork */}
    vec3 a0=vec3(0.,-.3,0.), a1=vec3(0.,fork,0.); float w0=tw, w1=tw*.7;
    if(pt>=${LIMB}){ vec4 c=clump(pt-${LIMB},e,k); a0=a1; a1=c.xyz; w0=tw*.7*.62*A.w; w1=0.; }
    ${'' /* from afar the trunk is one triangle as wide at its foot as up close and twice as tall, its tip in the crown where the
          limbs would be */}
    else if(P.y>1.5) a1.y=min(fork*2.+.3,max(fork,H*.92))*.5-.15;
    vec3 a=mix(a0,a1,P.y), ax=normalize(a1-a0+vec3(0.,1e-4,0.)), v=eye((modelMatrix*vec4(base+a,1.)).xyz), sd=cross(ax,v);
    sd=dot(sd,sd)>1e-6?normalize(sd):vec3(1.,0.,0.); vec3 vp=v-ax*dot(v,ax); vp=dot(vp,vp)>1e-6?normalize(vp):sd;
    q=a+sd*mix(w0,w1,P.y)*P.x; N=normalize(vp+sd*P.x*.9); vY=pt>=${LIMB}?.35:.3*P.y;
  } else {
    vec4 c=clump(pt-(pt>=${FAR}?${FAR}:${CLUMP}),e,k); float s=c.w; vY=mix(.8,1.,k);
    vec3 nc=normalize((c.xyz-cc)/cr);
    if(pt>=${FAR}){
      ${'' /* from afar a clump is a disc of the same size, facing the eye; the fragment shader rounds it and lights it as a ball */}
      vec3 v=eye((modelMatrix*vec4(base+c.xyz,1.)).xyz), rt=normalize(vec3(viewMatrix[0][0],viewMatrix[1][0],viewMatrix[2][0])), up=normalize(vec3(viewMatrix[0][1],viewMatrix[1][1],viewMatrix[2][1]));
      float he=e*(.85+.5*D.x), ah=s*.9, ab=sqrt(he*he*(1.-v.y*v.y)+ah*ah*v.y*v.y);
      q=c.xyz+vec3(0.,e*.15-D.x*e*mix(1.05,.4,D.y),0.)+rt*P.x*ah+up*P.y*ab; N=nc; vImp.xyz=vec3(P.xy,1.);
    } else {
      ${'' /* up close a clump is an icosahedron, its corners jittered; a weeping clump hangs, a low cap over sides that fall to a ragged hem, and a palm's is five fronds, the
            upper corners drawn out to their tips, each tip down or up as it falls, and the lower corners drawn in */}
      float ring=length(P.xz)*1.118, jr=.82+.36*hh(P*3.1+I*.01+float(pt)*.7), up=step(.2,P.y)*ring;
      float wd=D.x*(1.-D.y), rr=mix(1.,mix(.3,1.25,up),D.y)*jr, yy=P.y>0.?P.y*e*(1.+D.z*(pt==${CLUMP + 3}?2.2:.6))*mix(1.,.6,D.y)*(1.-.55*wd)
        :P.y*e*(.75+D.x*1.1*D.y)-wd*e*(1.5*min(-P.y*2.2,1.)+.6*(hh(P*7.3+I*.01+float(pt))-.5));
      yy-=ring*D.x*mix(e*.45,up*s*mix(.9,-.3,hh(P*5.7+I.zxy*.013+float(pt)*1.3)),D.y);
      float ph=(hh(I*.019+float(pt)*5.3)+r)*6.2832; vec2 xz=mat2(cos(ph),-sin(ph),sin(ph),cos(ph))*(P.xz*rr*s);
      vec3 o=vec3(xz.x,yy,xz.y); q=c.xyz+o; N=normalize(normalize(o/vec3(s*s,max(e*e,.01),s*s))+.7*nc); vY*=clamp(.28+.72*(P.y*.5+.5),0.,1.);
    }
  }
  if(whole(float(pt==0?4:pt>=${FAR}?pt-${FAR}:pt>=${CLUMP}?pt-${CLUMP}:pt-${LIMB}))) q=vec3(0.,-1e4,0.);
  finish(base,q,N); }`;
/* the nearest trees, each drawn whole as its variant (arbor.ts arborGeometry); the instance carries its tile's origin (org) */
const V_ARBOR = HEAD + /* glsl */ `
attribute vec2 org; attribute float shade, grp; attribute vec3 ctr;
void main(){${UNPLANTED}  bool wood=part<.5; head(wood); vImp=vec4(0.,0.,0.,sheen);
  vec3 base=vec3(org.x,0.,org.y)+I*.0625, P=position, q; float sy=f0<.01?1.:(1.-f1)/(1.-f0), ny;
  ${'' /* wood is stretched point by point to its fitted heights; a clump moves with its centre and is drawn to the height
        cy gives it (head()), so that one below the fork is not drawn out, nor a narrow tree's drawn to a needle */}
  if(wood){ q=place(P); if(P.y<.002) q.y=-.3; ny=P.y>f0?sy:f1/max(f0,.01); }
  else { vec3 o=(P-ctr)*vec3(gr,grE,gr); q=place(ctr+vec3(o.x,0.,o.z)); q.y+=o.y*cy; ny=cy/H; }
  vec3 n=normal; float k=clamp((P.y-base1)/max(1.-base1,.05),0.,1.), sh=shade;
  ${'' /* a clump is lit and shaded as part of the clump of the summary it belongs to, so that the clumps of one group read as one
        mass, as they are drawn from further off */}
  if(!wood&&grp<3.5){ int j=int(grp+.5); vec4 a=texelFetch(uArbor,ivec2(1+j,vi),0); vec3 d=(P-a.xyz)/vec3(a.w,max(texelFetch(uArbor,ivec2(5+j,vi),0).x,.02),a.w);
    sh=mix(sh,clamp(d.y*.5+.5,0.,1.),.75); n=normalize(n)+1.2*normalize(d+vec3(0.,.001,0.)); }
  n.xz=mat2(cos(rot),sin(rot),-sin(rot),cos(rot))*n.xz;
  vec3 N=normalize(n/vec3(R,H*ny,R));
  vY=wood?.35*min(fitY(P.y,f0,f1)/max(f1,.05),1.):mix(.8,1.,k)*clamp(.28+.72*sh,0.,1.);
  vFade=fadeAt(base); if(!whole(grp)) q=vec3(0.,-1e4,0.);
  finish(base,q,N); }`;
const FRAG = COMMON_FRAG + /* glsl */ `
uniform float uA2C; varying vec3 vW; varying vec3 vN; varying float vR; varying float vY; varying vec3 vLp; varying vec4 vCrown; varying vec4 vFlower; varying vec3 vBark; varying vec3 vSty; varying vec4 vImp;
float l3(vec3 i){ return h21(i.xy+vec2(i.z*7.31,i.z*3.17)); }
float vn(vec3 p){ vec3 i=floor(p), f=fract(p); f=f*f*(3.-2.*f);
  return mix(mix(mix(l3(i),l3(i+vec3(1,0,0)),f.x),mix(l3(i+vec3(0,1,0)),l3(i+vec3(1,1,0)),f.x),f.y),mix(mix(l3(i+vec3(0,0,1)),l3(i+vec3(1,0,1)),f.x),mix(l3(i+vec3(0,1,1)),l3(i+vec3(1,1,1)),f.x),f.y),f.z); }
${'' /* lit() (env.ts), with a eucalypt's sheen (sh, species.ts hasSheen): its leaves hang edge-on, so the sun lights the crown's
      sunny side less and more evenly, and their wax gives back the sky, the more where the crown turns from the eye; and on
      the side turned from the sun, which the sky alone lights, the wax gives back the sky's own colour (SKY_CAST): blue-green
      under a clear sky, grey under cloud, the more the face looks up at the sky; by day only, fading as the sun falls from
      30° to 10°, since the page's own light at dusk already lights every shade blue */}
vec3 litTree(vec3 alb, vec3 N, vec3 wp, float ao, float sh){
  float ndl=max(dot(N,uSunDir),0.), s=ndl>0.?shadowAt(wp,N)*cloudShadow(wp):0.;
  vec3 amb=mix(uGndCol,uSkyCol,N.y*.5+.5), moon=vec3(.10,.14,.24)*uMoon*max(dot(N,uMoonDir),0.);
  float f=1.-max(dot(N,normalize(cameraPosition-wp)),0.);
  float away=(1.-smoothstep(-.25,.15,dot(N,uSunDir)))*smoothstep(.17,.5,uSunDir.y);
  return alb*(uSunCol*mix(ndl,.25+.5*ndl,sh)*s+(amb+moon)*ao+uFlash*vec3(1.6,1.7,2.1))+uSkyCol*sh*(${glf(SHEEN_SKY)}*(.35+.65*f*f)+${glf(SKY_CAST)}*away*(N.y*.5+.5))*ao;
}
void main(){
  bool old=vSty.x>.5, semi=vSty.x<-.5, con=old&&vR>.86, trunk=vSty.z>.5; float r2=fract(vR*13.7), r3=fract(vR*31.3); vec3 N=normalize(vN); float bare=trunk?0.:1.-vCrown.a;
  float alpha=1., px=length(dFdx(vW)), limbs=0., y01=vY, dd=dot(vImp.xy,vImp.xy), fw=max(fwidth(dd),1e-4); bool imp=vImp.z>.5;
  float dz=fract(52.9829*fract(dot(gl_FragCoord.xy,vec2(.06711056,.00583715))));
  ${'' /* a clump from afar: a disc, lit as a ball */}
  if(imp){ if(dd>1.) discard; alpha=clamp((1.-dd)/(fw*1.5),0.,1.);
    vec3 rt=vec3(viewMatrix[0][0],viewMatrix[1][0],viewMatrix[2][0]), up=vec3(viewMatrix[0][1],viewMatrix[1][1],viewMatrix[2][1]), v=isOrthographic?vec3(viewMatrix[0][2],viewMatrix[1][2],viewMatrix[2][2]):normalize(cameraPosition-vW);
    N=normalize(normalize(rt*vImp.x+up*vImp.y+v*sqrt(1.-dd))+.7*N); y01*=clamp(.28+.72*(vImp.y*.5+.5),0.,1.); }
  ${'' /* a gum's crown is open: clumps of leaves with sky between them, near enough to see (drawn whole, it has its own) */}
#ifndef ARBOR
  if(!old&&!trunk&&!imp&&vSty.y>.5&&px<.15){ vec2 cc=vLp.xz*3.4+vLp.y*2.1, fc=fract(cc)-.5; if(h21(floor(cc)+vR*91.)<.16&&dot(fc,fc)<.06*(1.-px*6.6)) discard; }
#endif
#ifdef ARBOR
  ${'' /* drawn whole, a tree has its own limbs and twigs: in winter its clumps thin away and leave them */}
  if(bare>.02&&!trunk){ alpha*=1.-bare*(semi?.85:1.); if(alpha<.1||alpha<fract(dz*7.13+vR*3.1)) discard; }
#else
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
#endif
  vec3 g;
  if(old){
    g=mix(vec3(.115,.170,.070),vec3(.185,.225,.095),r2); if(con) g=mix(vec3(.060,.112,.072),vec3(.092,.140,.084),r2);
    vec3 fall=r3<.28?vec3(.62,.20,.07):r3<.55?vec3(.70,.40,.08):r3<.78?vec3(.66,.52,.12):vec3(.42,.30,.12); vec3 spr=mix(vec3(.42,.50,.20),vec3(.82,.55,.60),step(.9,r3));
    if(!con){ g=mix(g,fall,uAutumn*smoothstep(0.,.35,uAutumn+.35-r2*.5)); g=mix(g,spr,uSpring*.6); g=mix(g,mix(vec3(.20,.17,.15),vec3(.27,.23,.20),r2),bare); }
  } else if(trunk) g=vBark*(.9+.2*r2);
  else {
    g=vCrown.rgb*(.86+.28*r2);
    ${'' /* blossom: the whole crown's colour for a mass of it, in clusters that from afar blend into one colour; an even, faint
          tint for any other (BLOSSOM in species.ts) */}
    float fl=abs(vFlower.a); bool mass=vFlower.a>0.;
    if(fl>.01&&mass){
      float nr=fl*${glf(BLOSSOM.mass.near)}, fr=fl*${glf(BLOSSOM.mass.far)}, on=step(h21(floor(vLp.xy*13.+vLp.z*7.)+vR*53.),nr);
      g=mix(g,vFlower.rgb,mix(on*.92,fr,smoothstep(.04,.2,px)));
    } else if(fl>.01){
      ${'' /* any other: the whole crown moved BLOSSOM.some.far of the way toward the flower's colour as the eye sees it, which is
            taken in display values (the same share of light from a pale flower over a dark crown reads twice as strong), the
            same near and far. No dots: Viveka found them spotty (6 December 2026). */}
      g=pow(mix(pow(g,vec3(.4545)),pow(vFlower.rgb,vec3(.4545)),fl*${glf(BLOSSOM.some.far)}),vec3(2.2));
    }
    if(!semi) g=mix(g,vBark*mix(.55,.75,r2),bare*(1.-(mass?fl:0.))); else g=mix(g,vBark*mix(.55,.75,r2),limbs);
  }
  float ao=mix(.42,1.,smoothstep(.05,.85,y01)), sh=trunk?0.:vImp.w; vec3 alb=mix(g,vec3(.86,.89,.93),uSnow*smoothstep(.1,.8,N.y)*(con?.75:.5)); alb*=.9+.2*h21(floor(vLp.xy*9.)+vR*77.);
  vec3 c=litTree(alb,N,vW,ao,sh); float back=pow(max(dot(normalize(vW-cameraPosition),uSunDir),0.),3.); c+=g*uSunCol*back*.35*(1.-bare)*(1.-.75*sh);
  c+=vec3(1.,.72,.42)*alb*uLamps*.10*(1.-y01);
  if(uXray>.01) c=mix(c,c*.25,uXray);
  gl_FragColor=vec4(fog(c,vW,cameraPosition),alpha);
}`;
export const treeUniforms = { uKeep: { value: 1 }, uA2C: { value: 1 }, uTraits: SPECIES.uniform, uArbor: { value: arborTexture as THREE.Texture }, uYear: ERA_U.uYear, uNow: ERA_U.uNow, uEye: { value: new THREE.Vector3() }, uNear: { value: new THREE.Vector2(0, 1) } };
export const treeMaterial = new THREE.ShaderMaterial({ uniforms: { ...U, ...treeUniforms }, vertexShader: COMMON_VERT + V_BODY, fragmentShader: FRAG, alphaToCoverage: true });
const DEPTH_FRAG = `precision highp float; varying vec3 vLp; varying vec4 vCrown; varying vec3 vSty; varying vec4 vImp;
void main(){ float dz=fract(52.9829*fract(dot(gl_FragCoord.xy,vec2(.06711056,.00583715))));
  if(vImp.z>.5&&dot(vImp.xy,vImp.xy)>1.) discard; if(vSty.z<.5&&vLp.y>.2&&dz<(1.-vCrown.a)*.72) discard; }`;
export const treeDepth = new THREE.ShaderMaterial({ uniforms: { ...U, ...treeUniforms }, vertexShader: COMMON_VERT + V_BODY, fragmentShader: DEPTH_FRAG, colorWrite: false });
export const arborMaterial = new THREE.ShaderMaterial({ uniforms: { ...U, ...treeUniforms }, vertexShader: COMMON_VERT + V_ARBOR, fragmentShader: FRAG, defines: { ARBOR: 1 }, alphaToCoverage: true });
export const arborDepth = new THREE.ShaderMaterial({ uniforms: { ...U, ...treeUniforms }, vertexShader: COMMON_VERT + V_ARBOR, fragmentShader: DEPTH_FRAG, defines: { ARBOR: 1 }, colorWrite: false });
/** How solid a tree is drawn whose place, height and crown were mapped from the air but whose species is not recorded: fainter than a
 *  surveyed tree, and more solid than a vehicle whose place is estimated (fleet.ts GUESSED, 0.5). */
export const UNNAMED = 0.85;
/** The order such trees are drawn in: after all the solid things that may stand behind them (trees and people 8, vehicles 10, cars 11
 *  and 12), before clear glass (13); first their depth alone, so that of each only the nearest surface is blended, and a crown is
 *  as faint all over, its own far side not showing through. */
const FAINT_DEPTH = 12.4, FAINT = 12.5;
/* blended by a constant, since the alpha a tree's fragment writes is already its coverage of the pixel's samples */
const BLENDED: THREE.ShaderMaterialParameters = { depthWrite: false, blending: THREE.CustomBlending, blendSrc: THREE.ConstantAlphaFactor, blendDst: THREE.OneMinusConstantAlphaFactor, blendSrcAlpha: THREE.ZeroFactor, blendDstAlpha: THREE.OneFactor, blendAlpha: UNNAMED };
/* set a little back, so that the same surface passes when its colour follows; by the same everywhere, for an offset that grows with the
   slope lets what is behind a steep face through as dark seams */
const BEHIND: THREE.ShaderMaterialParameters = { colorWrite: false, polygonOffset: true, polygonOffsetFactor: 0, polygonOffsetUnits: 4 };
const like = (m: THREE.ShaderMaterial, p: THREE.ShaderMaterialParameters) => new THREE.ShaderMaterial({ uniforms: { ...U, ...treeUniforms }, vertexShader: m.vertexShader, fragmentShader: m.fragmentShader, defines: { ...m.defines }, alphaToCoverage: m.alphaToCoverage, ...p });
const treeFaint = like(treeMaterial, BLENDED), treeBehind = like(treeDepth, BEHIND), arborFaint = like(arborMaterial, BLENDED), arborBehind = like(arborDepth, BEHIND);
/** The meshes that draw a geometry of trees, `whole` if the nearest trees': the one that shows them, and for faint ones the one that lays down their depth first. */
export function treeMeshes(g: THREE.BufferGeometry, faint: boolean, whole = false): { mesh: THREE.Mesh; under: THREE.Mesh | null } {
  const mesh = new THREE.Mesh(g, faint ? (whole ? arborFaint : treeFaint) : whole ? arborMaterial : treeMaterial), under = faint ? new THREE.Mesh(g, whole ? arborBehind : treeBehind) : null;
  mesh.renderOrder = faint ? FAINT : 8; if (under) { under.renderOrder = FAINT_DEPTH; under.userData.under = true; } return { mesh, under };
}
/* the selected tree alone, for the selection mask (select.ts): every other tree's vertices are thrown away, and the
   fragments its shadow keeps are the ones the mask keeps */
const keepSel = (src: string) => appendToMain('uniform vec3 uSelAt;\n' + src, 'finish(base,q,N); }', ` if(length((modelMatrix*vec4(base,1.)).xz-uSelAt.xy)>uSelAt.z) ${SEL_DROP} `);
const SEL_TREE_FRAG = SEL_FRAG + DEPTH_FRAG.replace(/}\s*$/, ' selOut(false); }');
export const treeSel = maskMaterial({ uniforms: { ...U, ...treeUniforms }, vertexShader: keepSel(COMMON_VERT + V_BODY), fragmentShader: SEL_TREE_FRAG });
export const arborSel = maskMaterial({ uniforms: { ...U, ...treeUniforms }, vertexShader: keepSel(COMMON_VERT + V_ARBOR), fragmentShader: SEL_TREE_FRAG, defines: { ARBOR: 1 } });
/** Every material that draws a tree or its shadow, for the years to be compiled into (era.ts). */
export const treeMaterials = [treeMaterial, treeDepth, arborMaterial, arborDepth, treeFaint, treeBehind, arborFaint, arborBehind, treeSel, arborSel];

const LEAN = flag('nearLean', true, 'the nearest trees chosen without sorting every one within reach, and written straight into place');
/** A tile's trees as the nearest-trees pass reads them: the tile's instances, its origin, and how many of them it draws. */
export interface TreeSource { inst: Int16Array; kind: Uint16Array; ox: number; oz: number; count: number; /** drawn faint (UNNAMED) */ faint?: boolean; /** each tree's planting year and rate (era.ts TREE_ERA), once they are in */ grow?: Uint8Array }
/** Of the nearest trees, most stand beneath the eye or beside it, out of the picture, for the page looks down through a long lens. */
const TREE_CULL = flag('treeCull', false, 'of the nearest trees, drawn whole, only those in the picture drawn, and in the shadow map those whose shadow may be in it');
/** How far the camera may go before the shadow map is drawn again (Engine.shadow: 3 degrees each way about the focus, a fiftieth of its distance each way, a
 *  thirtieth nearer or further), as a share of the distance to the focus and of a tree's from the eye: so much wider is the picture taken for shadows. */
const STALE = { focus: 0.14, eye: 0.075 };
/** The lowest anything a shadow falls on may be, metres: the sea at its lowest. */
const LOWEST = -5;
/**
 * The nearest trees drawn whole (arbor.ts), up to `cap` of them within `reach` metres of the eye; the rest draw as clumps.
 * Each frame the eye moves, the trees within reach are found in the tiles about it, the nearest `cap` kept, and the radius
 * they reach set in uNear, over whose last `band` metres they give way, pixel by pixel, to their clumps. One mesh per form
 * and variant, and as many again for the trees drawn faint, instanced, each instance a copy of the tree's own `inst` and `kind` and its tile's origin.
 */
export class NearTrees {
  readonly group = new THREE.Group(); cap: number; reach: number; band = 30;
  /** how many trees each part has room for: the cap it was made with, which `cap` may lower but not raise */ readonly room: number;
  private parts: { g: THREE.InstancedBufferGeometry; m: THREE.Mesh; /** a faint part's depth, drawn first (treeMeshes) */ under: THREE.Mesh | null; inst: Int16Array; kind: Uint16Array; grow: Uint8Array; org: Float32Array; /** trees chosen */ n: number; /** of them, first in the arrays, those in the picture and then those whose shadow may be: how many the GPU holds */ up: number; /** the shadow map's stand-in under `cull` */ s?: THREE.Mesh }[] = [];
  /** ?perf=treeCull, kept here so that a measurement can turn it on one page */ cull = TREE_CULL;
  private d = new Float32Array(0); private who = new Int32Array(0); private src = new Int32Array(0); private last = new THREE.Vector3(1e9, 0, 0); private sig = '';
  /** how many trees are drawn whole; whether the last update chose them afresh */ drawn = 0; changed = false; private shown: THREE.Mesh[] = [];
  constructor(cap = 600, reach = 260) {
    this.cap = this.room = cap; this.kinds = new Uint8Array(cap); this.reach = reach; this.group.matrixAutoUpdate = false;
    // Each part's instances are made once, with room for every tree the cap allows, since all of them may be of one form and
    // variant: three.js fixes an instanced geometry's count at its first draw (_maxInstanceCount, from its instanced attributes)
    // and never draws more, so a part whose buffers grew later drew only as many trees as it first had room for, and the rest
    // were drawn neither near nor far. 96 parts of 600 take 1.2 MB; each choice uploads only the trees it wrote.
    for (const faint of [false, true]) arborMeshes().forEach((vs) => vs.forEach((geo) => {
      const g = new THREE.InstancedBufferGeometry(); for (const k of ['position', 'normal', 'part', 'shade', 'ctr', 'grp']) g.setAttribute(k, geo.getAttribute(k)); g.setIndex(geo.getIndex()); g.instanceCount = 0;
      const inst = new Int16Array(cap * 4), kind = new Uint16Array(cap * 2), grow = new Uint8Array(cap * 2), org = new Float32Array(cap * 2);
      g.setAttribute('inst', new THREE.InstancedBufferAttribute(inst, 4, true)); g.setAttribute('kind', new THREE.InstancedBufferAttribute(kind, 2, true)); g.setAttribute('grow', new THREE.InstancedBufferAttribute(grow, 2, true)); g.setAttribute('org', new THREE.InstancedBufferAttribute(org, 2));
      const { mesh: m, under } = treeMeshes(g, faint, true); for (const o of under ? [m, under] : [m]) { o.frustumCulled = false; o.matrixAutoUpdate = false; o.visible = false; this.group.add(o); } m.userData.cast = true; m.userData.depth = arborDepth; m.userData.n = 1;
      this.parts.push({ g, m, under, inst, kind, grow, org, n: 0, up: 0 });
    }));
  }
  private show(p: { m: THREE.Mesh; under: THREE.Mesh | null }, on: boolean) { p.m.visible = on; if (p.under) p.under.visible = on; }
  /** One part as drawn and as cast, for building their shaders early. */
  warmers() { return [arborMaterial, arborDepth].map((m) => new THREE.Mesh(this.parts[0].g, m)); }
  /** The meshes drawing the tree whose foot is at x,z whole, if any is. */
  holding(x: number, z: number): THREE.Mesh[] {
    const out: THREE.Mesh[] = [];
    for (const p of this.parts) { if (!p.m.visible) continue; for (let i = 0, n = p.g.instanceCount; i < n; i++) if (Math.abs(p.org[i * 2] + p.inst[i * 4] / 16 - x) < 0.3 && Math.abs(p.org[i * 2 + 1] + p.inst[i * 4 + 2] / 16 - z) < 0.3) { out.push(p.m); break; } }
    return out;
  }
  /** The form each trait row is drawn in (texel 2's alpha), read from the species texture. */
  private formOf(row: number, h: number): number {
    if (row === 0) return coneOf(h) ? FORM_KEYS.indexOf('conical') : FORM_KEYS.indexOf('ball');
    const im = (treeUniforms.uTraits.value as THREE.DataTexture).image; return Math.round((im.data as Float32Array)[(row * im.width + 2) * 4 + 3]);
  }
  /** Choose the nearest trees about `eye` from the tiles' trees; returns the meshes that drew any, for shadows. */
  update(sources: TreeSource[], eye: THREE.Vector3, on: boolean): THREE.Mesh[] {
    this.changed = false;
    if (!on || this.cap <= 0 || !sources.length) { if (this.drawn || treeUniforms.uNear.value.x) { for (const p of this.parts) { this.show(p, false); p.n = 0; } this.drawn = 0; treeUniforms.uNear.value.set(0, this.band); this.sig = ''; this.last.set(1e9, 0, 0); this.changed = true; } return []; }
    // choose again once the eye has moved a fiftieth of the radius, or the tiles or their counts have changed
    const cap = Math.min(this.cap, this.room); let sig = `${cap},${this.reach | 0}`; for (const S of sources) sig += `,${S.ox},${S.oz},${S.count}${S.grow ? 'g' : ''}`;
    const r = treeUniforms.uNear.value.x || this.reach;
    if (eye.distanceToSquared(this.last) < Math.max(1, (r * 0.02) ** 2) && sig === this.sig) return this.shown;
    this.last.copy(eye); this.sig = sig; this.changed = true;
    let n = 0; const r2 = this.reach * this.reach;
    for (let si = 0; si < sources.length; si++) {
      const S = sources[si], I = S.inst;
      for (let i = 0; i < S.count; i++) {
        const dx = S.ox + I[i * 4] / 16 - eye.x, dy = I[i * 4 + 1] / 16 - eye.y, dz = S.oz + I[i * 4 + 2] / 16 - eye.z, q = dx * dx + dy * dy + dz * dz;
        if (q >= r2) continue;
        if (n >= this.d.length) { const N = Math.max(1024, this.d.length * 2), d = new Float32Array(N), w = new Int32Array(N), s = new Int32Array(N); d.set(this.d); w.set(this.who); s.set(this.src); this.d = d; this.who = w; this.src = s; }
        this.d[n] = Math.sqrt(q); this.who[n] = i; this.src[n] = si; n++;
      }
    }
    // the radius the nearest `cap` reach: halfway between the last kept and the first not
    let R0 = this.reach;
    if (LEAN && n > cap) R0 = this.middle(n, cap); else if (n > cap) { const sorted = this.d.slice(0, n).sort(); R0 = (sorted[cap - 1] + sorted[cap]) / 2; }
    if (LEAN) return this.fill(sources, eye, n, R0);
    const count = new Int32Array(this.parts.length), pick: number[] = [];
    for (let k = 0; k < n; k++) if (this.d[k] < R0) {
      const S = sources[this.src[k]], i = this.who[k], h = treeHash(S.inst[i * 4], S.inst[i * 4 + 1], S.inst[i * 4 + 2]);
      const j = this.formOf(S.kind[i * 2], h) * VARIANTS + (h >>> 8) % VARIANTS + (S.faint ? this.parts.length / 2 : 0); pick.push(k, j); count[j]++;
    }
    const at = new Int32Array(this.parts.length);
    for (let x = 0; x < pick.length; x += 2) {
      const k = pick[x], j = pick[x + 1], p = this.parts[j], S = sources[this.src[k]], i = this.who[k], o = at[j]++;
      p.inst.set(S.inst.subarray(i * 4, i * 4 + 4), o * 4); p.kind.set(S.kind.subarray(i * 2, i * 2 + 2), o * 2); if (S.grow) { p.grow[o * 2] = S.grow[i * 2]; p.grow[o * 2 + 1] = S.grow[i * 2 + 1]; } else p.grow[o * 2] = 0; p.org[o * 2] = S.ox; p.org[o * 2 + 1] = S.oz;
    }
    const shown: THREE.Mesh[] = (this.shown = []); this.drawn = 0;
    this.parts.forEach((p, j) => { p.g.instanceCount = p.n = p.up = at[j]; this.show(p, at[j] > 0); this.drawn += at[j]; if (at[j]) { for (const k of ['inst', 'kind', 'grow', 'org']) { const a = p.g.getAttribute(k) as THREE.InstancedBufferAttribute; a.clearUpdateRanges(); a.addUpdateRange(0, at[j] * a.itemSize); a.needsUpdate = true; } shown.push(p.m); } });
    treeUniforms.uEye.value.copy(eye); treeUniforms.uNear.value.set(R0, Math.min(this.band, R0 * 0.3));
    return shown;
  }
  /** Halfway between the cap-th and the next of the n distances, found by partition: only those two are wanted, not all n in order. */
  private q = new Float32Array(0);
  private middle(n: number, cap: number): number {
    if (this.q.length < n) this.q = new Float32Array(this.d.length); const q = this.q; for (let i = 0; i < n; i++) q[i] = this.d[i];
    let lo = 0, hi = n - 1; while (lo < hi) { const v = q[(lo + hi) >> 1]; let i = lo, j = hi; while (i <= j) { while (q[i] < v) i++; while (q[j] > v) j--; if (i <= j) { const t = q[i]; q[i] = q[j]; q[j] = t; i++; j--; } } if (cap <= j) hi = j; else if (cap >= i) lo = i; else break; }
    // q[cap] is in its place, and none before it is greater: the cap-th is the greatest of those
    let last = -Infinity; for (let i = 0; i < cap; i++) if (q[i] > last) last = q[i]; return (last + q[cap]) / 2;
  }
  private at = new Int32Array(0);
  /** The trees nearer than R0 written straight into their parts, in the order they were found. */
  private fill(sources: TreeSource[], eye: THREE.Vector3, n: number, R0: number): THREE.Mesh[] {
    if (!this.at.length) this.at = new Int32Array(this.parts.length); const at = this.at.fill(0), D = this.d;
    for (let k = 0; k < n; k++) {
      if (!(D[k] < R0)) continue; const S = sources[this.src[k]], I = S.inst, i = this.who[k] * 4, a = this.who[k] * 2, x = I[i], y = I[i + 1], z = I[i + 2], row = S.kind[a], h = treeHash(x, y, z);
      const j = this.formOf(row, h) * VARIANTS + (h >>> 8) % VARIANTS + (S.faint ? this.parts.length / 2 : 0), p = this.parts[j], o = at[j]++, q = o * 4, r = o * 2;
      p.inst[q] = x; p.inst[q + 1] = y; p.inst[q + 2] = z; p.inst[q + 3] = I[i + 3]; p.kind[r] = row; p.kind[r + 1] = S.kind[a + 1]; if (S.grow) { p.grow[r] = S.grow[a]; p.grow[r + 1] = S.grow[a + 1]; } else p.grow[r] = 0; p.org[r] = S.ox; p.org[r + 1] = S.oz;
    }
    const shown = this.shown; shown.length = 0; this.drawn = 0;
    for (let j = 0; j < this.parts.length; j++) { const p = this.parts[j], c = at[j]; p.g.instanceCount = p.n = p.up = c; this.show(p, c > 0); this.drawn += c; if (!c) continue; for (const k of ['inst', 'kind', 'grow', 'org']) { const b = p.g.getAttribute(k) as THREE.InstancedBufferAttribute; b.clearUpdateRanges(); b.addUpdateRange(0, c * b.itemSize); b.needsUpdate = true; } shown.push(p.m); }
    treeUniforms.uEye.value.copy(eye); treeUniforms.uNear.value.set(R0, Math.min(this.band, R0 * 0.3)); return shown;
  }
  private seen = new Float64Array(28); private cast: THREE.Mesh[] = []; /** trees drawn for the eye and for the shadow, under `cull` */ inView = 0; casting = 0; private kinds: Uint8Array;
  /**
   * Under `cull`, after update(): each part's trees put in order, those in the picture first, then those whose shadow may fall in it, then the rest, which
   * are not drawn; returns the meshes for the shadow map. A tree is a ball round it. Its shadow lies within that ball moved down the sun's ray as far as the
   * sea, below which nothing is lit; a tree goes only if the ball stays outside one plane of the picture all the way, the picture widened by what the
   * camera may do before the shadow map is drawn again. As many meshes are returned as were chosen, some with no trees: their number is one of the things
   * that has the shadow map drawn again (Engine.shadow), and it is not to be drawn oftener for this.
   */
  view(frustum: THREE.Frustum, sun: THREE.Vector3, focus: number, eye: THREE.Vector3): THREE.Mesh[] {
    const K = this.seen, P = frustum.planes; let same = !this.changed, at = 0; const keep = (v: number) => { if (K[at] !== v) { K[at] = v; same = false; } at++; };
    for (let i = 0; i < 6; i++) { const p = P[i]; keep(p.normal.x); keep(p.normal.y); keep(p.normal.z); keep(p.constant); } keep(sun.x); keep(sun.y); keep(sun.z); keep(focus); if (same) return this.cast;
    const cast = this.cast, T = treeUniforms.uTraits.value as THREE.DataTexture, W = T.image.width, traits = T.image.data as Float32Array; cast.length = 0; this.inView = this.casting = 0;
    for (const p of this.parts) {
      const n = p.n; if (!n) continue; const { inst: I, kind: Q, org: O } = p, C = this.kinds; let a = 0, b = 0, moved = false;   // a: how many are in the picture; b: with them, how many cast into it
      for (let t = 0; t < n; t++) {
        const q = t * 4, up = Math.max(1, treeShare(p.grow, t)) /* taller in a year ahead */, H = (I[q + 3] / 10) * up, row = Q[t * 2], cw = (Q[t * 2 + 1] / 100) * up ** TREE_WIDE, x = O[t * 2] + I[q] / 16, foot = I[q + 1] / 16, y = foot + H * 0.5, z = O[t * 2 + 1] + I[q + 2] / 16;
        // the most a crown reaches (head() above), and a third over for the clumps at its edge and the wind
        const rad = Math.min(18, cw > 0 ? cw * 0.53 : Math.min(H * 0.44, 6.4) * (row ? Math.max(1, traits[(row * W + 3) * 4]) : 1)) * 1.35 + 1, R = Math.hypot(H * 0.65 + 1, rad);
        const down = Math.min(20000, (y + H + 1 - LOWEST) / Math.max(sun.y, 0.01)), wide = R + focus * STALE.focus + Math.hypot(x - eye.x, y - eye.y, z - eye.z) * STALE.eye; let kind = 0;
        for (let i = 0; i < 6; i++) { const N = P[i].normal, d = N.x * x + N.y * y + N.z * z + P[i].constant; if (d < -R) kind = 1; if (d < -wide && d - down * (N.x * sun.x + N.y * sun.y + N.z * sun.z) < -wide) { kind = 2; break; } }
        C[t] = kind; if (kind === 0) a++; if (kind < 2) b++;
      }
      // each tree out of its place changed for one that belongs there, and those in their places left alone
      const put = (from: number, to: number, kind: number, rest: number) => { for (let t = from, u = rest; t < to; t++) if (C[t] !== kind) { while (C[u] !== kind) u++; this.swap(p, t, u); C[u] = C[t]; C[t] = kind; u++; moved = true; } }; put(0, a, 0, a); put(a, b, 1, b);
      // sent to the GPU only when the order of those drawn has changed, or more are drawn than it holds
      if (moved || b > p.up) { p.up = b; if (b) for (const k of ['inst', 'kind', 'grow', 'org']) { const t = p.g.getAttribute(k) as THREE.InstancedBufferAttribute; t.clearUpdateRanges(); t.addUpdateRange(0, b * t.itemSize); t.needsUpdate = true; } }
      p.g.instanceCount = a; this.show(p, a > 0); this.inView += a; this.casting += b;
      let s = p.s; if (!s) { const g = new THREE.InstancedBufferGeometry(); for (const [k, t] of Object.entries(p.g.attributes)) g.setAttribute(k, t); g.setIndex(p.g.getIndex()); s = p.s = new THREE.Mesh(g, arborDepth); s.frustumCulled = false; s.matrixAutoUpdate = false; s.renderOrder = 8; s.userData = { cast: true, depth: arborDepth, n: 1 }; }
      (s.geometry as THREE.InstancedBufferGeometry).instanceCount = b; cast.push(s);
    }
    return cast;
  }
  private swap(p: { inst: Int16Array; kind: Uint16Array; grow: Uint8Array; org: Float32Array }, i: number, j: number) {
    for (let k = 0; k < 4; k++) { const t = p.inst[i * 4 + k]; p.inst[i * 4 + k] = p.inst[j * 4 + k]; p.inst[j * 4 + k] = t; }
    for (let k = 0; k < 2; k++) { const t = p.kind[i * 2 + k], u = p.org[i * 2 + k], v = p.grow[i * 2 + k]; p.grow[i * 2 + k] = p.grow[j * 2 + k]; p.grow[j * 2 + k] = v; p.kind[i * 2 + k] = p.kind[j * 2 + k]; p.kind[j * 2 + k] = t; p.org[i * 2 + k] = p.org[j * 2 + k]; p.org[j * 2 + k] = u; }
  }
}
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

/** Give a tile's trees another level's shape; returns the one they had. */
export function treeShape(g: THREE.BufferGeometry, to: THREE.BufferGeometry | Shape): Shape {
  const was = { position: g.getAttribute('position'), part: g.getAttribute('part'), index: g.getIndex() }, s = to instanceof THREE.BufferGeometry ? { position: to.getAttribute('position'), part: to.getAttribute('part'), index: to.getIndex() } : to;
  if (s.position !== was.position) { g.setAttribute('position', s.position); g.setAttribute('part', s.part); g.setIndex(s.index); } return was;
}
type Shape = { position: THREE.BufferAttribute | THREE.InterleavedBufferAttribute; part: THREE.BufferAttribute | THREE.InterleavedBufferAttribute; index: THREE.BufferAttribute | null };

export const lampMaterial = new THREE.ShaderMaterial({
  uniforms: { ...U }, transparent: true, depthWrite: false, blending: THREE.AdditiveBlending,
  vertexShader: COMMON_VERT + `uniform float uPx; varying float vA; void main(){ vec4 w=modelMatrix*vec4(position.xyz,1.); w.y+=7.5; vec4 mv=viewMatrix*w; gl_Position=projectionMatrix*mv; float s=2.4/(uPx*-mv.z); gl_PointSize=clamp(s,1.6,22.); vA=min(1.,s/1.6); }`,
  fragmentShader: `precision highp float; uniform float uLamps; varying float vA; void main(){ vec2 p=gl_PointCoord*2.-1.; float d=dot(p,p); if(d>1.) discard; gl_FragColor=vec4(vec3(1.,.70,.40)*(exp(-d*5.)*1.2+exp(-d*28.)*3.2)*uLamps*vA,1.); }`,
});
