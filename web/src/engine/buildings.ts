import * as THREE from 'three';
import { COMMON_FRAG, COMMON_VERT, FAR_MASK, U } from './env.ts';
import { SEL_FRAG, maskMaterial } from './select.ts';
import { GLASS_FRAG } from './glass.ts';
import { TALL_VERT } from './tall.ts';
import { ERA_HEAD, ERA_U, ERA_VERT, SPAN_FRAG } from './era.ts';
import { KEPT_FRAG, SINK, SINK_VERT, SUNK } from './focus.ts';

const VERT = COMMON_VERT + ERA_HEAD + SINK_VERT + /* glsl */ `
attribute vec4 pos4; attribute vec4 attr; varying vec3 vW; varying vec3 vP; varying float vH; varying vec4 vA; varying vec2 vL; varying vec3 vN; uniform float uFine;
void main(){ vec3 p=pos4.xyz; vN=vec3(0.); vH=pos4.w*4095.875; vA=floor(attr*255.+.5);
  // a painted piece's last number is its height in metres and, for each axis, how many sixty-fourths it lies from its sixteenth (tools/bake/fine.py)
  if(uFine>.5&&vA.w>14.5&&vA.w<42.5){ float k=floor(pos4.w*32767.+.5); vH=floor(k/64.); k-=vH*64.; p+=(vec3(mod(k,4.),mod(floor(k/4.),4.),floor(k/16.))-2.)/131068.;
    // 42 is a rounded thing, a face: the way its surface looks rides in the low bits of its colour and its height (fine.py), to be blended over each triangle so that none shows; from here on it is 15
    if(vA.w>41.5){ float h=vH+512., c=vA.x*65536.+vA.y*256.+vA.z, n=mod(c,512.)*32.+mod(h,32.), q=floor(c/512.); vH=floor(h/32.);
      vec2 e=vec2(floor(n/128.),mod(n,128.))/63.-1.; vN=vec3(e.x,1.-abs(e.x)-abs(e.y),e.y); if(vN.y<0.) vN.xz=(1.-abs(vN.zx))*vec2(vN.x<0.?-1.:1.,vN.z<0.?-1.:1.); vN=normalize(vN);
      vec3 col=vec3(floor(q/1024.),mod(floor(q/32.),32.),mod(q,32.))/31.; vA=vec4(floor(col*col*255.+.5),15.); } }
  ${ERA_VERT}
  vec4 w=modelMatrix*vec4(p,1.); vP=p*2047.9375; vL=vP.xz; ${TALL_VERT} ${SINK} vW=w.xyz; gl_Position=projectionMatrix*viewMatrix*w;
#ifdef ERA
  if(up<=0.) gl_Position=vec4(0.,0.,2.,1.);
#endif
  ${SUNK}
}`;

// styles: 0 wood 1 brick 2 brownstone 3 stone 4 concrete 5 glass 6 industrial 7 civic 8 structure 9 modern
const FRAG = COMMON_FRAG + GLASS_FRAG + /* glsl */ `
#ifdef ERA
varying float vPale;
#define PLAIN max(uPlain,vPale)
#else
#define PLAIN uPlain
#endif
#define FACES 20.371832715762604
varying vec3 vW; varying vec3 vP; varying float vH; varying vec4 vA; varying vec2 vL; varying vec3 vN; uniform float uMode,uMaskLo; uniform vec4 uGala; uniform sampler2D uPicture,uPictureAt;
// A bump map: the wall's light tilted by a surface's slopes, g along the wall (t) and up it, so that it looks raised without a triangle. A wall turned from the sun
// catches none of it, and one the sun rakes no more than three times what it has.
vec3 bump(vec3 n,vec3 t,vec2 g){ g*=min(1.,1.2/max(length(g),1e-4)); vec3 b=normalize(n-t*g.x-vec3(0.,1.,0.)*g.y); float s=max(dot(n,uSunDir),0.); return normalize(b-uSunDir*max(dot(b,uSunDir)-s*3.,0.)); }
float mortar(float d,float j,float w){ return clamp((min(d+w*.5,j*.5)-max(d-w*.5,-j*.5))/w,0.,1.); }   // how much of a pixel w wide, d from a joint's middle, is joint
// Brickwork in the wall's plane: q along it and up it in metres, w a pixel's size there. k 0 is smooth brick, 1 rock-faced, 2 long thin brick in mixed colours, 4 old brick
// in English bond (a course of stretchers, a course of headers), 5 the same in garden-wall bond (three courses to one), its headers often burnt blue, 6 split-faced block 400 by 200 mm,
// 7 new brick in mixed greys and browns with pale joints, 8 panels of terracotta faience 330 mm high with dark joints, drawn as courses alone, since a pier's face or a fin is one panel wide. Old brick is 230 by 85 mm with its joint. Gives the
// colour and the slopes g. Past the size where a course is a pixel it is the paint's own colour, which the bricks and joints average to.
vec3 brickwork(vec3 own,vec2 q,vec2 w,int k,out vec2 g){
  bool old=k==4||k==5; float c=k==2?.0533:k==6?.2:k==8?.33:old?.085:.0858, L=k==8?900.:k==2||k==6?.40:old?.23:.24, j=k==8?.016:k==1?.013:.010, r, y, id, dx, hl=L*.5; if(k==6) q.y-=.1; if(k==8) q+=vec2(300.,-.14); r=floor(q.y/c); y=q.y-(r+.5)*c;   // the block's courses fall at odd tenths of a metre, as the Evan Burge Building's do
  float m4=mod(r,4.);   // the long brick's bond, read from a photograph of Ryall: two courses of whole bricks half a brick apart, then two with headers and cut pieces worked in, every 2 m
  if(k==2&&m4<1.5){ bool d=m4<.5; float x=q.x-(d?.2:0.), n=floor(x*.5), a=x-n*2., i=0., lo=0., hi=.12; vec4 s=d?vec4(.68,1.08,1.2,1.6):vec4(.8,1.08,1.48,1.6);
    if(a>=.12){ i=1.; lo=.12; hi=.52; } if(a>=.52){ i=2.; lo=.52; hi=s.x; } if(a>=s.x){ i=3.; lo=s.x; hi=s.y; } if(a>=s.y){ i=4.; lo=s.y; hi=s.z; } if(a>=s.z){ i=5.; lo=s.z; hi=s.w; } if(a>=s.w){ i=6.; lo=s.w; hi=2.; }
    id=n*7.+i; hl=(hi-lo)*.5; dx=a-(lo+hi)*.5; }
  else if((k==4&&mod(r,2.)<.5)||(k==5&&m4<.5)){ float x=q.x/L*2.+.5; id=floor(x); dx=(x-id-.5)*L*.5; hl=L*.25; }   // headers, each over the middle of a stretcher or of a joint
  else { float x=q.x/L+(k==4?0.:.5*mod(r,2.)+(k==5?.5:0.)); id=floor(x); dx=(x-id-.5)*L; }
  float near=1.-smoothstep(.35,.95,max(w.y/c,w.x/(L*.6))), ey=c*.5-abs(y), ex=hl-abs(dx), gap=1.-(1.-mortar(ey,j,w.y))*(1.-mortar(ex,j,w.x)), part=1.-(1.-j/c)*(1.-j/L);
  float h=h21(vec2(id,r)), h2=h21(vec2(r+31.,id+17.)), grey=dot(own,vec3(.3,.59,.11)); vec3 b=own, m;
  if(k==0){ b*=mix(vec3(.93,.91,.87),vec3(1.07,1.09,1.13),h); if(h2>.93) b*=.86; m=mix(own,vec3(grey),.45)*1.04; }
  else if(k==1){ b*=.84+.32*h; m=own*.42; }
  else if(k==4){ bool head=hl<L*.3; b*=(.74+.5*h)*(head?vec3(1.1,1.,.93):vec3(.95,1.,1.05)); if(h2>.88) b*=vec3(.62,.66,.74); else if(h2<(head?.2:.05)) b*=vec3(1.3,1.1,.9); m=vec3(grey)*vec3(2.7,2.5,2.1); }
  else if(k==5){ b*=.8+.38*h; if(h2>(hl<L*.3?.5:.93)) b=mix(b,vec3(dot(b,vec3(.3,.59,.11))),.3)*vec3(.8,.76,.86); m=mix(own,vec3(grey),.65)*2.2; }
  else if(k==6){ b*=.88+.22*h; m=own*.72; }
  else if(k==8){ float n0=textureGrad(uNoise,vec2(q.x*.19,r*.137),vec2(w.x*.19,0.),vec2(0.)).r; b*=mix(vec3(.90,.84,.80),vec3(1.09,1.15,1.17),smoothstep(.25,.75,n0)); m=own*.30; }   // fired a shade apart, some pinker; the shade drifts along a course, as no upright joint parts it
  else if(k==7){ b*=(.66+.68*h)*mix(vec3(1.1,1.,.88),vec3(.9,1.,1.12),h2); m=vec3(grey)*vec3(3.3,3.2,2.9); }
  else { b*=.72+.5*h; b=h2<.11?b*vec3(1.34,1.08,.82):h2>.62?mix(b,vec3(dot(b,vec3(.3,.59,.11))),.75)*vec3(.98,1.,1.1):b; m=mix(own,vec3(grey),.5)*.62; }
  float e=k==1?.022:k==6?.03:.007, a=k==1?.75:k==6?.5:.55, fine=1.-smoothstep(e*.6,e*2.2,max(w.x,w.y));   // the brick's edges fall away into the joint
  g=-a*fine*vec2(sign(dx)*smoothstep(j*.5+e,j*.5,ex),sign(y)*smoothstep(j*.5+e,j*.5,ey));
  if(k==1||k==6){ float z=k==6?1.1:1.9; vec2 u=q*z+vec2(h,h2), ux=vec2(w.x*z,0.), uy=vec2(0.,w.y*z); float n0=textureGrad(uNoise,u,ux,uy).r; g+=(vec2(textureGrad(uNoise,u+vec2(.02,0.),ux,uy).r,textureGrad(uNoise,u+vec2(0.,.02),ux,uy).r)-n0)*1.9+vec2(h2-.5,h-.5)*.55; b*=.82+.36*n0; }
  else g+=vec2(h2-.5,h-.5)*(k==2?.10:k==8?0.:.05);
  g*=(1.-gap)*near; float mean=(1.-part)+part*dot(m,vec3(.3,.59,.11))/max(grey,1e-3); return mix(own,mix(b,m,gap)/mean,near); }
float hewn(vec2 p,vec2 x,vec2 y){return textureGrad(uNoise,p*.21,x*.21,y*.21).r*.5+textureGrad(uNoise,p*.63+.37,x*.63,y*.63).r*.32+textureGrad(uNoise,p*1.9+.71,x*1.9,y*1.9).r*.18;}
// The face of a dressed stone, left to the weather: q along it and up it in metres, w a pixel's size there. A fine grain, faint level bedding, and grey where the wet
// runs and sits, in patches wider than a stone; the whole keeps the paint's own colour.
vec3 weathered(vec3 own,vec2 q,vec2 w,out vec2 g){
  vec2 a=q*3.7, ax=vec2(w.x*3.7,0.), ay=vec2(0.,w.y*3.7); float n0=textureGrad(uNoise,a,ax,ay).r, near=1.-smoothstep(.012,.05,max(w.x,w.y));
  g=(vec2(textureGrad(uNoise,a+vec2(.02,0.),ax,ay).r,textureGrad(uNoise,a+vec2(0.,.02),ax,ay).r)-n0)*.3*near;
  float bed=textureGrad(uNoise,q*vec2(.09,1.3)+.31,vec2(w.x*.09,0.),vec2(0.,w.y*1.3)).r, wet=textureGrad(uNoise,q*vec2(.31,.07)+.17,vec2(w.x*.31,0.),vec2(0.,w.y*.07)).r, sit=textureGrad(uNoise,q*.17+.53,vec2(w.x*.17,0.),vec2(0.,w.y*.17)).r;
  float stain=smoothstep(.48,.74,wet*.5+sit*.5), grey=dot(own,vec3(.3,.59,.11)); return mix(own,vec3(grey)*vec3(1.02,1.,.93)*.66,stain*.62)*(1.05+.16*(bed-.5)+.14*(n0-.5)*near); }
// A picture worn by a face (pictures.ts): its colour where this point falls on it, and the slopes of its relief along the wall and up it. The face's row says where its middle and foot
// stand; u runs to the right of someone facing it, so front and back, and every side of a post, wear it alike and letters read the right way. Heights are the sheet's lower half.
vec3 picture(int row,vec3 at,vec3 t,out vec2 g){
  vec4 a=texelFetch(uPictureAt,ivec2(0,row),0), b=texelFetch(uPictureAt,ivec2(1,row),0), c=texelFetch(uPictureAt,ivec2(2,row),0); g=vec2(0.); if(a.w<=0.) return vec3(.10,.14,.18);
  vec2 whole=vec2(textureSize(uPicture,0)), px=1./whole, e=.5/(c.zw*whole); float x=dot(at.xz-a.xy,t.xz), m=b.w>0.?sign(x):1.;
  vec2 q=vec2(b.w>0.?(abs(x)-b.w)/a.w:x/a.w+.5,(at.y-a.z)/b.x), dx=dFdx(q)*c.zw, dy=dFdy(q)*c.zw;
  q=vec2(clamp(q.x,e.x,1.-e.x),b.y>.5?fract(q.y):clamp(q.y,e.y,1.-e.y)); vec2 o=c.xy+vec2(q.x,1.-q.y)*c.zw, lo=o+vec2(0.,.5);
  float h=textureGrad(uPicture,lo,dx,dy).r, near=1.-smoothstep(1.5,5.,max(length(dx*whole),length(dy*whole)));
  if(near>0.) g=(vec2(textureGrad(uPicture,lo+vec2(px.x,0.),dx,dy).r,textureGrad(uPicture,lo-vec2(0.,px.y),dx,dy).r)-h)*b.z*c.zw*whole/vec2(a.w,b.x)*near*vec2(m,1.);
  return textureGrad(uPicture,o,dx,dy).rgb; }
// Cut and laid surfaces, each of them triangles saved: q along the wall and up it in metres, w a pixel's size there. k 0 is fine-jointed ashlar, weathered, in courses 470 mm high;
// 1 tiles 330 mm square, each cut in four facets like a stone; 2 a course of dentils, 180 mm apart; 3 sheet zinc with a standing seam every 600 mm; 4 a fluted shaft; 5 rock-faced
// bluestone in courses 280 mm high, its stones of uneven length and shade, the joints pale in a lighter wall and dark in a darker one;
// 6 smooth stone or render channelled in courses 344 mm high; 7 a dentil course of a tooth every 250 mm; 8 sawn bluestone, 3 feet by 1, in level courses from 0 m, its stones a shade apart. Each fades to
// the paint's own colour where its pattern is about a pixel, which the pattern averages to.
vec3 carved(vec3 own,vec2 q,vec2 w,int k,out vec2 g){ g=vec2(0.);
  if(k==0){ vec2 g0; vec3 b=weathered(own,q,w,g0); float c=.47, L=1.2, j=.008, r=floor(q.y/c), y=q.y-(r+.5)*c, x=q.x/L+.5*mod(r,2.), id=floor(x), dx=(x-id-.5)*L, ey=c*.5-abs(y), ex=L*.5-abs(dx);
    float near=1.-smoothstep(.06,.22,max(w.y,w.x*.5)/c), gap=1.-(1.-mortar(ey,j,w.y))*(1.-mortar(ex,j,w.x)), h=h21(vec2(id,r)), fine=1.-smoothstep(.006,.02,max(w.x,w.y));
    g=g0-.4*fine*near*vec2(sign(dx)*smoothstep(.012,.004,ex),sign(y)*smoothstep(.012,.004,ey)); return b*mix(1.,mix(mix(.95,1.06,h),.58,gap),near); }
  if(k==1){ vec2 c=(q-vec2(0.,.14))/.33, id=floor(c), u=(c-id-.5)*2.; float near=1.-smoothstep(.12,.45,max(w.x,w.y)/.33), h=h21(id), up=h>.5?1.:-1.; bool side=abs(u.x)>abs(u.y);
    g=(side?vec2(sign(u.x),0.):vec2(0.,sign(u.y)))*up*-.55*near; float e=1.-smoothstep(0.,.05+max(w.x,w.y)*6.,1.-max(abs(u.x),abs(u.y))); return own*mix(1.,(side?.93:1.07)*(1.-.35*e)*mix(.95,1.07,h)*1.04,near); }
  if(k==6){ float c=.344, y=fract((q.y-.202)/c)-.5, a=w.y/c, near=1.-smoothstep(.2,.7,a), e=.5-abs(y), ch=1.-smoothstep(.035,.06+a,e); g=vec2(0.,sign(y)*.9*ch*smoothstep(.0,.03,e))*near; float n0=textureGrad(uNoise,q*.31,vec2(w.x*.31,0.),vec2(0.,w.y*.31)).r;
    return own*mix(1.,(.96+.08*n0)*mix(1.04,.52,ch),near); }
  if(k==2||k==7){ float c=k==2?.18:.25, x=fract(q.x/c), near=1.-smoothstep(.2,.6,w.x/c), a=w.x/c, t=smoothstep(.22-a*.5,.22+a*.5,x)*(1.-smoothstep(.78-a*.5,.78+a*.5,x)); g=vec2((x<.5?-1.:1.)*.8*smoothstep(.1,.02,abs(abs(x-.5)-.25)),0.)*near*t; return own*mix(1.,mix(.34,1.52,t),near)*mix(1.,1.,near); }
  if(k==3){ float c=.6, x=(fract(q.x/c)-.5)*c, n=floor(q.x/c), near=1.-smoothstep(.1,.35,w.x/c), d=abs(x), s=1.-smoothstep(.016,.03+w.x,d); g=vec2(sign(x)*.9*s*smoothstep(.0,.008,d),0.)*near; float streak=textureGrad(uNoise,q*vec2(1.1,.07),vec2(w.x*1.1,0.),vec2(0.,w.y*.07)).r;
    return own*mix(1.,mix(.9+.2*streak,1.28,s)*mix(.96,1.04,h21(vec2(n,3.))),near); }
  if(k==5){ float c=.28, j=.016, r=floor(q.y/c), y=q.y-(r+.5)*c, P=mix(1.1,1.5,h21(vec2(r,5.))), x=q.x/P+h21(vec2(r,9.)), pair=floor(x), cut=mix(.34,.66,h21(vec2(pair,r+3.))), b2=step(cut,x-pair), L=P*mix(cut,1.-cut,b2), id=pair*2.+b2, dx=(x-pair-mix(cut*.5,.5+cut*.5,b2))*P, ey=c*.5-abs(y), ex=L*.5-abs(dx), h=h21(vec2(id,r)), h2=h21(vec2(r+31.,id+17.));
    float near=1.-smoothstep(.3,.9,w.y/c), gap=1.-(1.-mortar(ey,j,w.y))*(1.-mortar(ex,j,w.x)), part=1.-(1.-j/c)*(1.-j/.62), fine=1.-smoothstep(.02,.07,max(w.x,w.y)), z=1.3; vec2 u=q*z+vec2(h,h2), ux=vec2(w.x*z,0.), uy=vec2(0.,w.y*z); float n0=textureGrad(uNoise,u,ux,uy).r;
    g=(-.5*fine*vec2(sign(dx)*smoothstep(.04,.008,ex),sign(y)*smoothstep(.04,.008,ey))+(vec2(textureGrad(uNoise,u+vec2(.02,0.),ux,uy).r,textureGrad(uNoise,u+vec2(0.,.02),ux,uy).r)-n0)*1.5+vec2(h2-.5,h-.5)*.35)*(1.-gap)*near;
    float lum=dot(own,vec3(.3,.59,.11)), pale=mix(.8,2.1,smoothstep(.15,.23,lum)); vec3 b=own*(.76+.44*h)*mix(vec3(1.03,1.,.96),vec3(.98,1.,1.02),h2)*(.84+.32*n0); return mix(own,mix(b,lum*pale*vec3(1.03,1.,.94),gap)/(1.+part*(pale-1.)),near); }
  if(k==8){ float c=.3048, L=.9144, j=.007, r=floor(q.y/c), y=q.y-(r+.5)*c, x=q.x/L+.5*mod(r,2.)+.26*h21(vec2(r,7.)), id=floor(x), dx=(x-id-.5)*L, ey=c*.5-abs(y), ex=L*.5-abs(dx), h=h21(vec2(id,r)), h2=h21(vec2(r+31.,id+17.));
    float near=1.-smoothstep(.35,.95,max(w.y/c,w.x/(L*.6))), gap=1.-(1.-mortar(ey,j,w.y))*(1.-mortar(ex,j,w.x)), part=1.-(1.-j/c)*(1.-j/L), fine=1.-smoothstep(.003,.009,max(w.x,w.y));
    vec3 b=own*(.84+.32*h)*mix(vec3(1.03,1.,.95),vec3(.97,1.,1.05),h2)*(h2>.93?.84:h2<.05?1.16:1.);
    g=(-.3*fine*vec2(sign(dx)*smoothstep(j*.5+.004,j*.5,ex),sign(y)*smoothstep(j*.5+.004,j*.5,ey))+vec2(h2-.5,h-.5)*.025)*(1.-gap)*near; return mix(own,mix(b,own*.52,gap)/(1.-part*.48),near); }
  float c=.072, x=fract(q.x/c)-.5, near=1.-smoothstep(.16,.5,w.x/c); g=vec2(-x*2.4*step(abs(x),.42),0.)*near; return own*mix(1.,mix(1.2,.76,smoothstep(.5,.0,abs(x))),near); }
vec3 pick(vec3 a,vec3 b,vec3 c,vec3 d,float r){return r<.25?a:r<.5?b:r<.75?c:d;}
void main(){
  REFLCLIP
  // buildings have no bottoms: seen from under the water, the mirror would look up into their dark insides
  if(uRefl>.5&&!gl_FrontFacing) discard;
  if(uMode>1.5&&farMasked(vL,uMaskLo)) discard;
  vec3 N=normalize(cross(dFdx(vP),dFdy(vP))); vec3 V=normalize(cameraPosition-vW); if(dot(N,V)<0.) N=-N;
  // nor does the mirror keep undersides: a face that looks down has no light here, so every overhang seen from below (the
  // council's surveyed tiers in Melbourne have floors where they jut out) broke into black flecks on the water beside it
  if(uRefl>.5&&N.y<-.5) discard;
#ifdef ERA
  // a building that is planned (ahead.ts): its colour alone, a line at each floor, and by night a little light of its own
  if(vPale<-.5){ vec3 own=mix(floor(vA.xyz+.5)/255.,N.y>.32?vec3(.80,.78,.73):vec3(.72,.70,.65),uPlain); float f=vP.y/3.25, w=max(fwidth(f),1e-4), e=fract(f);
    if(N.y<.5) own*=1.-.34*(1.-smoothstep(.08,.08+w,min(e,1.-e)))*(1.-smoothstep(.2,.6,w));
    vec3 pc=lit(own,N,vW,1.)+own*uLamps*.07; if(uXray>.01) pc=mix(pc,pc*.28+vec3(.012,.018,.026),uXray); gl_FragColor=vec4(fog(pc,vW,cameraPosition),1.); return; }
#endif
  // Paint: a piece of a hand-built landmark that carries its own colour where a building's style, chance and height are
  // (tools/bake/bake.py packs it; tools/bake/cities/painted.py makes such pieces). Tint 15 is floodlit at night; 16 is lit
  // itself, as bulbs, neon and glowing eyes are; 17 stands in the dark; 18 is window glass; 19 is
  // clear glass, which near tiles draw see-through (clearMaterial) and a far one as a window; 20 is white steel by day that coloured
  // light washes at night, to its top; 21 is pale concrete under such a light, its walls only; 22 is rough-hewn stone, in the dark as 17 is; 23 to 41 are below, and 42, a rounded thing that the vertex shader makes 15 with a surface of its own. It is drawn here and leaves: nothing below is touched,
  // because the lit windows hang on the last bit of a building's numbers, and a compiler given other code around them rounds
  // them otherwise.
  // but 23 with a red of 1 and a blue of 255, which no lamplit colour has, is a picture, its green the picture's row: floodlit as 15 is, and flat on its tops and undersides
  if(abs(vA.w-23.)<.5&&vA.x<1.5&&vA.x>.5&&vA.z>254.5){ vec3 t=normalize(vec3(N.z,1e-6,-N.x)), n=N, own; vec2 g; bool side=abs(N.y)<.7; if(!side) t=vec3(1.,0.,0.);
    own=picture(int(vA.y+.5),vec3(vW.x,vP.y,vW.z),t,g); if(side&&uRefl<.5) n=bump(N,t,g); vec3 glow=own*uLamps*mix(.16,.05,smoothstep(.3,.6,N.y));
    if(PLAIN>0.){ own=mix(own,N.y>.32?vec3(.80,.78,.73):vec3(.72,.70,.65),PLAIN); n=normalize(mix(n,N,PLAIN)); }
    float ps=uSnow*smoothstep(.45,.8,N.y)*.3; own=mix(own,vec3(.88,.90,.94),ps); own*=1.-.2*uWet*(1.-ps);
    vec3 pc=lit(own,n,vW,1.)*mix(1.,.8,uLamps)+glow*1.15; if(uXray>.01) pc=mix(pc,pc*.28+vec3(.012,.018,.026),uXray);
    gl_FragColor=vec4(fog(pc,vW,cameraPosition),1.); return;
  }
  // 23 stands under its building's own lamps, which burn all day: whatever its colour, they add warm light to it, which by day warms the shade and at
  // night is what it is seen by. The light falls off above the lamps; pure white is a lamp itself.
  if(abs(vA.w-23.)<.5){ vec3 own=floor(vA.xyz+.5)/255.; bool lamp=min(own.r,min(own.g,own.b))>.995;
    vec3 glow=own*(lamp?vec3(1.15,1.,.74):vec3(.52,.34,.155)*mix(1.,.3,smoothstep(4.5,12.,vH)))*(1.-PLAIN);
    if(PLAIN>0.) own=mix(own,N.y>.32?vec3(.80,.78,.73):vec3(.72,.70,.65),PLAIN);
    float ps=uSnow*smoothstep(.45,.8,N.y)*.3; own=mix(own,vec3(.88,.90,.94),ps); own*=1.-.2*uWet*(1.-ps);
    vec3 pc=lit(own,N,vW,1.)*mix(1.,.8,uLamps)+glow; if(uXray>.01) pc=mix(pc,pc*.28+vec3(.012,.018,.026),uXray);
    gl_FragColor=vec4(fog(pc,vW,cameraPosition),1.); return;
  }
  // 24 to 26 are brick, laid in the shader: courses, joints and the brick's own relief, all in one plane, its tops and undersides left plain; 27 is dressed stone,
  // weathered on every face; 28 to 31 are old brick in two bonds, split-faced block and a mixed new brick, and 32 terracotta faience in panels, laid as 24 to 26 are; 33 to 40 are ashlar, faceted tiles, dentils, seamed zinc, flutes, bluestone, channelled courses and wider dentils (carved, above). They stand in the dark as 17 does.
  if(vA.w>23.5&&vA.w<42.5){ vec3 own=floor(vA.xyz+.5)/255., glow=own*uLamps*.046, n=N;
    if(abs(vA.w-27.)<.5&&uRefl<.5){ vec3 t=abs(N.y)>.7?vec3(1.,0.,0.):normalize(vec3(-N.z,0.,N.x)), u=abs(N.y)>.7?vec3(0.,0.,1.):vec3(0.,1.,0.); t=abs(N.y)>.7?t:abs(N.x)>abs(N.z)?vec3(0.,0.,sign(t.z)):vec3(sign(t.x),0.,0.);
      vec3 dx=dFdx(vP), dy=dFdy(vP); vec2 w=max(vec2(length(vec2(dot(dx,t),dot(dy,t))),length(vec2(dot(dx,u),dot(dy,u)))),1e-4), g; own=weathered(own,vec2(dot(vP,t),dot(vP,u)),w,g); if(abs(N.y)<.7) n=bump(N,t,g); }
    // along the wall it is measured on the map's own axis, drawn out for the slant in three steps, so that pieces of one wall a hair out of true keep one pattern: a brick is within 8% of its length
    else if(abs(vA.w-27.)>.5&&abs(N.y)<(abs(vA.w-36.)<.5?.93:.5)){ bool ew=abs(N.z)>abs(N.x); vec2 h=normalize(abs(N.xz)); float c=max(h.x,h.y); vec3 t=normalize(vec3(-N.z,0.,N.x)); t*=(ew?t.x:t.z)<0.?-1.:1.;
      vec2 q=vec2((ew?vP.x:vP.z)*(c>.927?1.035:c>.819?1.145:1.31),vP.y), w=max(fwidth(q),1e-4), g; own=vA.w>32.5?carved(own,q,w,int(vA.w-32.5),g):brickwork(own,q,w,int(vA.w-23.5),g); if(uRefl<.5) n=bump(N,t,g); }
    if(PLAIN>0.){ own=mix(own,N.y>.32?vec3(.80,.78,.73):vec3(.72,.70,.65),PLAIN); n=normalize(mix(n,N,PLAIN)); }
    float ps=uSnow*smoothstep(.45,.8,N.y)*.3; own=mix(own,vec3(.88,.90,.94),ps); own*=1.-.2*uWet*(1.-ps);
    vec3 pc=lit(own,n,vW,1.)*mix(1.,.8,uLamps)+glow; if(uXray>.01) pc=mix(pc,pc*.28+vec3(.012,.018,.026),uXray);
    gl_FragColor=vec4(fog(pc,vW,cameraPosition),1.); return;
  }
  if(vA.w>14.5&&vA.w<22.5){
    // a rounded thing takes its light from the surface its triangles stand for, and looks for shadow from a little off itself, or each triangle turned from the sun would shade its neighbour
    bool round_=dot(vN,vN)>.2; if(round_){ vec3 S=normalize(vN); N=dot(S,N)<0.?-S:S; }
    bool rough=vA.w>21.5, beam=vA.w>19.5&&!rough, stone=vA.w>20.5&&!rough, pane=vA.w>17.5&&!beam&&!rough; vec3 hue=floor(vA.xyz+.5)/255., own=stone?vec3(.51,.427,.322):beam?vec3(1.):hue, pe=hue*uLamps*(pane?0.:stone?1.-smoothstep(.3,.6,N.y):beam?mix(1.,.6,smoothstep(40.,170.,vH)):vA.w>16.5?.04:vA.w>15.5?1.:mix(.16,.05,smoothstep(.3,.6,N.y))*mix(1.,.06,smoothstep(6.,38.,vH)));   // floodlights stand at the foot and are aimed at walls: a roof gets their spill, a tower's top next to nothing
    if(PLAIN>0.) own=mix(own,N.y>.32?vec3(.80,.78,.73):vec3(.72,.70,.65),PLAIN);
    float ps=uSnow*smoothstep(.45,.8,N.y)*.3; own=mix(own,vec3(.88,.90,.94),ps); own*=1.-.2*uWet*(1.-ps);
    if(rough){ vec3 ra=abs(N), rT=ra.y>.7||ra.z>ra.x?vec3(1.,0.,0.):vec3(0.,0.,1.), rU=ra.y>.7?vec3(0.,0.,1.):vec3(0.,1.,0.), px3=dFdx(vP), py3=dFdy(vP); vec2 rq=vec2(dot(vP,rT),dot(vP,rU)), rx=vec2(dot(px3,rT),dot(px3,rU)), ry=vec2(dot(py3,rT),dot(py3,rU)); float rp=max(length(rx),length(ry)); if(rp<.09&&uRefl<.5){   // the face of a hewn stone: light tilted by a surface of breaks 10 to 30 cm across, until they are a pixel or two
      float e=.01, h0=hewn(rq,rx,ry), near=1.-smoothstep(.04,.09,rp), sun=max(dot(N,uSunDir),0.); vec2 g=vec2(hewn(rq+vec2(e,0.),rx,ry)-h0,hewn(rq+vec2(0.,e),rx,ry)-h0)/e*mix(.045,.11,smoothstep(.15,.7,sun))*near; g*=min(1.,1.1/max(length(g),1e-4));   // softer where the sun rakes the wall, or its breaks go black
      vec3 B=normalize(N-rT*g.x-rU*g.y); N=normalize(B-uSunDir*max(dot(B,uSunDir)-sun*1.6,0.)); own*=1.+(.4*h0-.2)*near; } }   // and a wall turned from the sun catches none of it
    vec3 pc=lit(own,N,round_?vW+N*.12:vW,1.)*(pane?1.:mix(1.,beam?.15:.8,uLamps))+pe*1.15;
    // 18 is a window: the sky in its glass by day; at night a lamp behind most panes, each pane its own
    if(pane){ vec3 R=reflect(-V,N); float fr=.08+.8*pow(1.-max(dot(N,V),0.),4.); pc=mix(pc,sky(vec3(R.x,max(R.y,.02),R.z)),fr*.6*(1.-PLAIN));
      float face=floor(atan(N.x,-N.z)*FACES+.5), th=face/FACES, u=dot(vP.xz,vec2(cos(th),sin(th))); vec3 s=storeys(vA.xyz);
      if(s.x>0.&&N.y>.7) pc+=lit(vec3(.4),N,vW,1.)*uLamps;   // the top of a window's ledge, not a window
      else if(s.x>0.){ float work=smoothstep(6.,8.5,uHour)*(1.-smoothstep(17.5,21.5,uHour));
        float tw=(floor(atan(N.x,-N.z)*9.+.62)-.12)/9.;   // rounded, in steps of 6 degrees: a narrow pane's points lie on the bake's grid, so its facing may be a degree out, and hundreds of metres from the map's middle that would fray a room's edge. Melbourne's streets fall mid-step
        pc+=roomLight(s,dot(vP.xz,vec2(cos(tw),sin(tw))),vP.y,-V,N,work,max(length(dFdx(vP)),length(dFdy(vP))))*uLamps*.6+own*uLamps*.03; }
      else { // a shop's, a lobby's or an old building's: which rooms are lit drifts along the wall and up it, with no grid for a pane to straddle
        vec2 q=vec2(u*.0013+th*.37,vP.y*.0016); pc+=mix(vec3(1.,.70,.40),vec3(1.,.84,.60),noise(q*.6+.5))*uLamps*(.07+.55*smoothstep(.34,.46,noise(q)))*mix(1.,.4,smoothstep(15.,60.,vH)); }
    }
    #ifdef CLEAR
      // one pane: a little of its own colour, and the sky the more it is seen aslant; at night the glow along the
      // skyline is mostly hidden by what stands across the street, and would hang in the pane as a haze
      vec3 cr=reflect(-V,N); float cf=.06+.8*pow(1.-max(dot(N,V),0.),4.), ca=.13+.87*cf; vec3 cc=mix(lit(own,N,vW,1.),sky(vec3(cr.x,max(cr.y,.02),cr.z))*mix(1.,.12,uLamps*(1.-smoothstep(.1,.6,cr.y))),cf/ca);
      gl_FragColor=vec4(fog(cc,vW,cameraPosition),ca*(1.-.6*uXray)); return;
    #endif
    if(uXray>.01) pc=mix(pc,pc*.28+vec3(.012,.018,.026),uXray);
    gl_FragColor=vec4(fog(pc,vW,cameraPosition),1.); return;
  }
  int st=int(vA.x+.5); float r=floor(vA.y+.5)/255., H=floor(vA.z+.5); int tint=int(vA.w+.5); float r2=fract(r*7.31+.13), r3=fract(r*17.7+.41); float px=max(length(dFdx(vP)),length(dFdy(vP)));
  vec3 wall,roof; float fh=3.3, ww=2.6, wf=.46, wfh=.5; float glass=0.;
  if(st==0){ wall=pick(vec3(.72,.69,.60),vec3(.62,.64,.60),vec3(.76,.72,.65),vec3(.50,.55,.57),r); wall=mix(wall,pick(vec3(.62,.47,.36),vec3(.66,.60,.42),vec3(.44,.50,.43),vec3(.80,.79,.75),r2),step(.55,r3)); roof=pick(vec3(.30,.28,.27),vec3(.37,.33,.30),vec3(.34,.35,.36),vec3(.42,.34,.29),r2); fh=2.9; ww=2.9; wf=.3; wfh=.42; }
  else if(st==1){ wall=pick(vec3(.43,.235,.18),vec3(.50,.295,.225),vec3(.39,.225,.18),vec3(.54,.37,.29),r); roof=pick(vec3(.34,.32,.31),vec3(.46,.44,.42),vec3(.28,.27,.27),vec3(.52,.50,.47),r2); fh=3.2; ww=2.3; wf=.38; wfh=.52; }
  else if(st==2){ wall=pick(vec3(.40,.25,.20),vec3(.46,.30,.23),vec3(.52,.36,.28),vec3(.42,.22,.17),r); roof=pick(vec3(.30,.29,.29),vec3(.36,.36,.38),vec3(.41,.38,.35),vec3(.27,.26,.27),r2); fh=3.4; ww=2.2; wf=.42; wfh=.56; }
  else if(st==3){ wall=pick(vec3(.72,.67,.58),vec3(.66,.61,.53),vec3(.76,.72,.65),vec3(.60,.56,.50),r); roof=vec3(.48,.47,.45); fh=3.6; ww=2.4; wf=.42; wfh=.55; }
  else if(st==4){ wall=pick(vec3(.60,.58,.54),vec3(.66,.63,.57),vec3(.54,.53,.51),vec3(.58,.52,.46),r); roof=vec3(.50,.49,.47); fh=3.5; ww=2.2; wf=.62; wfh=.5; }
  else if(st==5){ wall=pick(vec3(.22,.30,.36),vec3(.28,.36,.40),vec3(.18,.24,.30),vec3(.34,.38,.40),r); roof=vec3(.42,.43,.44); fh=3.9; ww=1.6; wf=.88; wfh=.84; glass=1.; }
  else if(st==6){ wall=pick(vec3(.60,.59,.56),vec3(.52,.42,.35),vec3(.66,.64,.60),vec3(.48,.50,.52),r); roof=pick(vec3(.60,.60,.59),vec3(.70,.70,.69),vec3(.50,.50,.50),vec3(.44,.43,.42),r2); fh=4.6; ww=5.5; wf=.4; wfh=.28; }
  else if(st==7){ wall=pick(vec3(.70,.66,.58),vec3(.55,.31,.24),vec3(.64,.62,.58),vec3(.73,.70,.64),r); roof=pick(vec3(.40,.39,.38),vec3(.38,.46,.42),vec3(.45,.43,.41),vec3(.32,.33,.35),r2); fh=3.9; ww=3.; wf=.4; wfh=.56; }
  else if(st==8){ wall=vec3(.62,.60,.57); roof=vec3(.60,.585,.56); wf=0.; }
  else { wall=pick(vec3(.56,.55,.53),vec3(.64,.60,.55),vec3(.40,.38,.37),vec3(.58,.40,.31),r); roof=vec3(.52,.51,.49); fh=3.4; ww=2.1; wf=.6; wfh=.62; glass=.35; }
  if(tint==2){ wall=vec3(.13,.21,.30); fh=3.8; ww=1.5; wf=.97; wfh=.9; glass=1.; }
  if(tint==9){ wall=vec3(.84,.84,.82); roof=vec3(.80,.80,.78); }
  ${'' /* a roof without walls, a slab on posts (tools/bake/roofs.py): plain metal */}
  if(tint==7){ wall=vec3(.56,.57,.57); wf=0.; }
  wall=mix(vec3(dot(wall,vec3(.333))),wall,.92); wall*=.92+.18*r3;
  float up=N.y, spec=0.; vec3 alb; vec3 emit=vec3(0.); float ao=1., wash=0.;   // wash: how much of the wall here is window
  if(up>.32){ alb=roof*(.9+.2*r3); float pitched=1.-smoothstep(.93,.985,up); alb*=.94+.1*noise(vP.xz*.07+r);
    if(pitched>.5&&px<.5) alb*=.93+.09*step(.5,fract(vP.y*3.2));
    if(pitched<.5&&st!=0&&st!=8&&tint!=7){ float g=h21(floor(vP.xz/5.)+r*91.); alb=mix(alb,alb*.72,step(.94,g)*smoothstep(3.,.8,px)); } ao=1.;
  } else {
    ${'' /* the facade tangent comes from a quantized bearing, so windows hold still however noisy the derivative normal is: 32 to a quarter turn, so the four sides of a block fall alike between the steps */}
    float face=floor(atan(N.x,-N.z)*FACES+.5), th=face/FACES; vec2 tq=vec2(cos(th),sin(th)); float u=dot(vP.xz,tq); float v=vH; alb=wall;
    float win=0., lum=0., id=0.; float top=step(v,H-.5);
    if(wf>.01&&v>0.){
      float fu=u/ww, fv=v/fh; vec2 ce=floor(vec2(fu,fv)); vec2 fr=fract(vec2(fu,fv))-.5; float ax=px/ww, ay=px/fh; float lod=smoothstep(.95,.34,max(ax,ay*.8)), lodF=smoothstep(1.25,.5,ay);
      float wx=smoothstep(wf*.5+ax*.5,wf*.5-ax*.5,abs(fr.x)), wy=smoothstep(wfh*.5+ay*.5,wfh*.5-ay*.5,abs(fr.y-.04)); if(st==5&&r2<.4) wx=1.; if(st==4&&r2>.6) wx=1.;
      ${'' /* too far to resolve windows, a facade still shows its floors as bands of glazing */}
      win=mix(mix(wf*wfh*.92,wy*wf*.96,lodF),wx*wy,lod)*top; id=h21(ce+vec2(r*311.,face));
      vec3 gl=mix(vec3(.13,.15,.17),vec3(.26,.31,.35),r3); alb=mix(alb,mix(gl,wall*.55,glass*.35),win*(.86));
      if(st!=5&&px<.45&&lod>.5) alb*=1.-.18*smoothstep(wf*.5+.06,wf*.5,abs(fr.x))*smoothstep(wfh*.5+.02,wfh*.5+.10,-(fr.y-.04)+.02)*(1.-win);
      ${'' /* who is awake: homes peak in the evening, offices in the day with a sparse late floor */}
      float hr=uHour, home=smoothstep(16.,19.5,hr)*(1.-smoothstep(21.8,25.,hr))+(1.-smoothstep(0.,1.2,hr))*.28+smoothstep(5.2,7.,hr)*(1.-smoothstep(7.5,9.5,hr))*.6, off=smoothstep(6.,8.5,hr)*(1.-smoothstep(17.5,21.5,hr))+.36;
      bool office=H>42.||st==5||st==4||st==7||st==6; float occ=office?off*.56+.06:home*.42+.03; if(st==6) occ*=.35; if(st==3) occ*=.8;
      occ*=mix(.3,1.2,smoothstep(.12,.55,fract(r*29.3))); ${'' /* some buildings are simply dark tonight */}
      float fl=h21(vec2(ce.y,r*97.)); float oc=office?occ*(.25+1.15*step(.45,fl)*fl)*(.45+.75*r3):occ*(.5+r3); float on=step(id,oc); float flick=h21(ce+r*13.);
      vec3 lc=office?mix(vec3(1.,.83,.60),vec3(.80,.89,1.),step(.62,h21(vec2(ce.y*.37,r*71.)))*.85):mix(vec3(1.,.58,.26),vec3(1.,.77,.50),flick); if(flick>.965&&!office) lc=vec3(.45,.6,1.);
      float blk=h21(floor(vec2(u/11.,v/(fh*3.)))+r*53.); float Lf=office?step(h21(vec2(ce.y,r*191.)),oc*1.15)*(.3+.6*blk):oc*(.3+1.2*blk*blk);
      float L=mix(mix(oc*(.25+1.3*blk*blk),Lf,lodF),on*(.35+1.1*flick*flick),lod); lum=win*L*uLamps*(tint==2?.4:1.); emit+=lc*lum*(office?.95:1.05);
      float floorLine=smoothstep(.06,.0,abs(fract(fv)-.02))*lod; if(st==4||st==3||st==9) alb*=1.-.1*floorLine;
      ${'' /* ground-floor glow for shops */}
      if((st==1||st==3||st==9||st==5)&&v<4.&&r3>.45) emit+=vec3(1.,.78,.5)*uLamps*.3*smoothstep(.2,1.,v)*(h21(vec2(floor(u/7.),r*31.))>.45?1.:.1)*(1.-smoothstep(1.5,6.,px)*.6);
      spec=win*(.35+glass*.5); wash=win;
    }
    if(st==0&&px<.25) alb*=.95+.07*step(.5,fract(v*4.));
    if(st==2&&v<1.4) alb*=.85; if(v>H-.7&&st!=0&&st!=8&&H>6.) alb*=1.1;
    ao=mix(.52,1.,smoothstep(-1.,9.,v)); if(glass>.5) ao=mix(ao,1.,.3);
  }
  if(tint==1&&H>40.&&up>.12&&up<.93&&vH>H*.72){ alb=vec3(.93,.66,.17); spec=.6; emit+=vec3(1.,.72,.28)*uLamps*.3; } ${'' /* only the curved dome is gilded */}
  if(tint==3&&vH>H*.6){ alb=vec3(.88,.87,.83); emit*=0.; spec=0.; }
  if(tint==5&&up<=.32) alb=mix(alb,vec3(.09,.23,.16),.85);
  if(tint==6){ alb=vec3(.92,.92,.94); emit=mix(vec3(1.,.96,.92),vec3(1.,.12,.08),smoothstep(.22,.3,abs(vH/max(H,1.)-.55)))*uLamps*1.4; }
  if(st==8){ ao=.95; if(up>.93){ alb=mix(alb,vec3(.235,.235,.24),.72); emit+=vec3(1.,.72,.42)*uLamps*.12*(.6+.8*noise(vP.xz*.02)); } else emit+=vec3(1.,.8,.55)*uLamps*(tint==9?.09:.03); }
  ${'' /* hand-built landmarks (tools/bake/cities/sydney_landmarks.py): 10 tiled shells, floodlit at night · 11 granite-faced podium, paved on top
          · 12 bronze foyer glass, warm inside at night · 13 painted bridge steel · 14 granite pylons, floodlit */}
  if(tint==10){ alb=vec3(.91,.90,.85)*(.97+.05*noise(vP.xz*.6+vP.y*.3)); spec=.25; ao=1.; emit=vec3(1.,.95,.86)*uLamps*.3; }
  if(tint==11){ alb=up>.93?vec3(.74,.66,.58):vec3(.62,.50,.42)*(.95+.06*noise(vP.xz*.4+vP.y)); emit=vec3(1.,.8,.55)*uLamps*(up>.93?.06:.02); }
  if(tint==12){ alb=vec3(.10,.08,.07); spec=.45; emit=vec3(1.,.74,.44)*uLamps*.5; }
  if(tint==13){ alb=vec3(.34,.36,.39); spec=.06;
    ${'' /* the arch is lit cool white from the deck: its undersides most, the lower chord more than the top; the legs below the deck get a little */}
    float arch=smoothstep(54.,60.,vH)*(1.15-.55*smoothstep(58.,134.,vH)), legs=.35*(1.-smoothstep(44.,48.,vH))*smoothstep(6.,30.,vH); emit=vec3(.70,.85,1.)*uLamps*(arch+legs)*(N.y<-.3?.40:up>.6?.05:.145); }
  if(tint==14){ alb=vec3(.71,.66,.56)*(.95+.07*noise(vP.xz*.3+vP.y*.25)); 
    ${'' /* amber by night, from lamps at the foot and more at the deck; for the fireworks those behind the harbour side go red */}
    float lamp=max(1.-smoothstep(6.,52.,vH)*.82,smoothstep(51.,57.,vH)*(1.-smoothstep(58.,92.,vH)*.72))*(.5+.5*abs(dot(N.xz,uGala.xy)))*(.75+.5*noise(vP.xz*.021+vP.y*.013)), red=uGala.w*step(dot(vW.xz,uGala.xy),uGala.z)*smoothstep(34.,58.,vH);
    emit=alb*mix(vec3(1.,.40,.035),vec3(1.,.07,.025),red)*lamp*(up>.93?.06:.46)*uLamps; }
  if(PLAIN>0.){ vec3 pc=up>.32?vec3(.80,.78,.73):vec3(.72,.70,.65); alb=mix(alb,pc,PLAIN); spec*=1.-PLAIN; }
  float sn=uSnow*smoothstep(.45,.8,up)*(st==8?.3:.94); alb=mix(alb,vec3(.88,.90,.94),sn); alb*=1.-.2*uWet*(1.-sn);
  ${'' /* no wall in a lit city is black: dark glass and dark brick give back the glow of the streets and the sky */}
  if(up<=.32&&st!=8&&(tint<10||tint>14)) alb+=vec3(.92,1.,1.14)*max(0.,mix(.66,.38,wash)-dot(alb,vec3(.333)))*uLamps*(1.-PLAIN);
  vec3 c=lit(alb,N,vW,ao);
  if(spec>.01){ vec3 R=reflect(-V,N); float fr=.06+.82*pow(1.-max(dot(N,V),0.),4.); vec3 s=sky(vec3(R.x,max(R.y,.02),R.z)); float skyK=mix(.55,1.,smoothstep(-.1,.4,R.y)); s=mix(uGndCol*1.2,s,skyK);
    c=mix(c,s*(.75+.25*r3),spec*fr*(st==5?.95:.6)); c+=uSunCol*pow(max(dot(R,uSunDir),0.),90.)*spec*.55*(1.-uCloud); }
  ${'' /* the street's lamps reach the foot of every wall, and the city's glow a little of the rest */}
  if(st!=8&&(tint<10||tint>14)) c+=alb*vec3(1.,.86,.66)*uLamps*(1.-PLAIN)*(up>.6?.012:mix(.075,.014,smoothstep(3.,30.,vH)));
  c+=emit*1.15;
  ${'' /* aviation beacons on the tallest roofs: a lamp every 18 m round the highest edge, never smaller than a pixel or so */}
  if(H>120.&&vH>H-6.&&up<.5){ float th=floor(atan(N.x,-N.z)*FACES+.5)/FACES, rad=max(.45,px*.8); vec2 d=vec2((fract(dot(vP.xz,vec2(cos(th),sin(th)))/18.)-.5)*18.,vH-H+1.);
    c+=vec3(1.,.07,.04)*uLamps*.8*smoothstep(rad,rad*.35,length(d))*(.35+.65*smoothstep(-.2,.8,sin(uTime*1.6+r*20.))); }
  if(uXray>.01){ c=mix(c,c*.28+vec3(.012,.018,.026),uXray); }
  gl_FragColor=vec4(fog(c,vW,cameraPosition),1.);
}`;
export function buildingMaterial(far: boolean) {
  return new THREE.ShaderMaterial({ uniforms: { ...U, ...ERA_U, uMode: { value: far ? 2 : 0 }, uMaskLo: { value: 0 } }, vertexShader: VERT, fragmentShader: FRAG, side: THREE.DoubleSide });
}

/** Clear glass (tint 19): blended, but in the opaque pass, in renderOrder with the rest of the city, as cars.ts does it. Only the faces
 *  toward the camera, so a pane, which is a closed box, is one layer. */
export function clearMaterial() {
  return new THREE.ShaderMaterial({ defines: { CLEAR: 1 }, uniforms: { ...U, ...ERA_U, uMode: { value: 0 }, uMaskLo: { value: 0 } }, vertexShader: VERT, fragmentShader: FRAG, side: THREE.FrontSide, transparent: false, depthWrite: false,
    blending: THREE.CustomBlending, blendSrc: THREE.SrcAlphaFactor, blendDst: THREE.OneMinusSrcAlphaFactor, blendSrcAlpha: THREE.OneFactor, blendDstAlpha: THREE.OneMinusSrcAlphaFactor });
}

/** A building's shadow as tall as it stands in the year shown (era.ts). */
const DEPTH_ERA = `\n#ifdef ERA\n vec4 vA=floor(attr*255.+.5); float vH=pos4.w*4095.875; if(vA.w>14.5&&vA.w<42.5) vH=floor(floor(pos4.w*32767.+.5)/64.); if(vA.w>41.5) vH=floor((vH+512.)/32.);\n#endif\n${ERA_VERT}\n`, DEPTH_GONE = '\n#ifdef ERA\n if(up<=0.) gl_Position=vec4(0.,0.,2.,1.);\n#endif\n';
/** Depth-only material used by the shadow pass for static meshes. */
export const depthMaterial = new THREE.ShaderMaterial({
  uniforms: { ...ERA_U }, vertexShader: ERA_HEAD + '\n#ifdef ERA\nattribute vec4 attr; varying vec3 vDeck;\n#endif\nattribute vec4 pos4; void main(){ vec3 p=pos4.xyz;' + DEPTH_ERA + 'gl_Position=projectionMatrix*modelViewMatrix*vec4(p,1.);' + DEPTH_GONE + '\n#ifdef ERA\n vDeck=vec3((modelMatrix*vec4(p,1.)).xz,step(254.5,er.w));\n#endif\n}', fragmentShader: 'precision highp float;' + SPAN_FRAG + '\n#ifdef ERA\nvarying vec3 vDeck;\n#endif\nvoid main(){\n#ifdef ERA\n if(vDeck.z>.5&&noSpan(vDeck.xy)) discard;\n#endif\n}', side: THREE.DoubleSide, colorWrite: false,
  polygonOffset: true, polygonOffsetFactor: 1.6, polygonOffsetUnits: 2,
});

/** The same for a far tile's buildings: where a near tile is drawn, its own buildings cast the shadows, not their simpler far shapes. */
export const farDepthMaterial = new THREE.ShaderMaterial({
  uniforms: { ...ERA_U, uMaskLo: { value: 0 } }, vertexShader: ERA_HEAD + '\n#ifdef ERA\nattribute vec4 attr;\n#endif\nattribute vec4 pos4; varying vec2 vL; void main(){ vL=pos4.xz*2047.9375; vec3 p=pos4.xyz;' + DEPTH_ERA + 'gl_Position=projectionMatrix*modelViewMatrix*vec4(p,1.);' + DEPTH_GONE + '}',
  fragmentShader: 'varying vec2 vL; uniform float uMaskLo;\n' + FAR_MASK + 'void main(){ if(farMasked(vL,uMaskLo)) discard; }', side: THREE.DoubleSide, colorWrite: false,
  polygonOffset: true, polygonOffsetFactor: 1.6, polygonOffsetUnits: 2,
});

/** The same two while a building is looked at by itself (focus.ts): what has sunk casts no shadow. */
export const sinkDepth = (far: boolean) => new THREE.ShaderMaterial({
  uniforms: { ...U, ...ERA_U, uMaskLo: { value: 0 } }, vertexShader: VERT, fragmentShader: far ? farDepthMaterial.fragmentShader : 'void main(){}', side: THREE.DoubleSide, colorWrite: false,
  polygonOffset: true, polygonOffsetFactor: 1.6, polygonOffsetUnits: 2,
});
/** A bridge's, while only the land is kept: the one looked at still casts its own. */
export const keptDepth = new THREE.ShaderMaterial({
  uniforms: { ...U, ...ERA_U }, vertexShader: 'attribute vec4 pos4; varying vec2 vK; void main(){ vec4 w=modelMatrix*vec4(pos4.xyz,1.); vK=w.xz; gl_Position=projectionMatrix*viewMatrix*w; }',
  fragmentShader: 'precision highp float; varying vec2 vK;\n' + SPAN_FRAG + KEPT_FRAG + 'void main(){ if(!kept(vK)) discard;\n#ifdef ERA\n if(noSpan(vK)) discard;\n#endif\n}', side: THREE.DoubleSide, colorWrite: false, polygonOffset: true, polygonOffsetFactor: 1.6, polygonOffsetUnits: 2,
});

/** The selected building alone, for the selection mask (select.ts): what of the tile lies in its box and, where they are
 *  known, carries its chance and height bytes. A hand-painted piece carries its colour there instead, and is kept by the box. */
export function buildingSel(far: boolean) {
  return maskMaterial({ uniforms: { ...U, ...ERA_U, uMode: { value: far ? 2 : 0 }, uMaskLo: { value: 0 } }, vertexShader: VERT, side: THREE.DoubleSide, fragmentShader: COMMON_FRAG + SEL_FRAG + /* glsl */ `
varying vec3 vW; varying vec3 vP; varying float vH; varying vec4 vA; varying vec2 vL; uniform float uMode,uMaskLo; uniform vec4 uSelBox; uniform vec3 uSelAttr;
void main(){
  if(uMode>1.5&&farMasked(vL,uMaskLo)) discard;
  if(vW.x<uSelBox.x||vW.x>uSelBox.z||vW.z<uSelBox.y||vW.z>uSelBox.w) discard;
  ${'' /* walls run on a few metres below the ground they stand on (bake.py extrude), which the ground hides; the outline
        goes round what stands above it */}
  if(vH<0.) discard;
  ${'' /* a far tile's simpler building stands a little lower than the near one (bake.py emit_mid) */}
  if(!(vA.w>14.5&&vA.w<42.5)&&uSelAttr.z<1.5){ if(abs(vA.z-uSelAttr.y)>max(1.5,uSelAttr.y*.14)) discard; if(uSelAttr.z<.5&&abs(vA.y-uSelAttr.x)>.5) discard; }
  selOut(false); }` });
}
/** What a building's face carries at a pixel (its chance, height and tint bytes), read back once for a click, to know it by. */
export const buildingProbe = new THREE.ShaderMaterial({ uniforms: { ...U, ...ERA_U }, vertexShader: VERT, fragmentShader: 'varying vec4 vA; void main(){ gl_FragColor=vec4(vA.yzw,255.)/255.; }', side: THREE.DoubleSide });
