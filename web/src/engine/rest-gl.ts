import { SHADOW_PX } from './people-gl.ts';
import { palette } from './rest-figures.ts';

/** The shaders that draw people at rest (rest.ts builds the buffers; docs/active-travel/AT_REST_PLAN.md, "The drawing"). Every
 *  instance is one person the page has chosen to show (rest-plan.ts): iP their place in the tile's frame and the way they face
 *  (an angle: the way is (cos, 0, sin)); iA pose, size against an adult, and two hashes (clothes, legs and hair); iB the skin's
 *  hash, a hash for where the figure gives way to its mark, kind (0 adult, 1 under five, 2 school age) and the lamp of a lit
 *  path. Up close a figure of boxes (rest-figures.ts restGeometry), beyond uRest.x a card (as the walkers' marks), none beyond
 *  uRest.y; shadows near the eye. */

const HEAD = /* glsl */ `
attribute vec4 iP, iA, iB;
uniform float uPx, uFocusDist, uLamps; uniform vec3 uSunDir;
${'' /* x: the figures' reach, metres; y: the marks' farthest; z: the smallest a mark is drawn, pixels; w: a child's head against an adult's */}
uniform vec4 uRest;
${palette()}
${'' /* how tall a pose stands, metres for an adult */}
float tall(int pose){ return pose>=5?1.72:pose>=3?.3:.92; }
`;

/** A figure: each of the ten boxes runs between two joints of the pose, in the person's own frame (x the way they face, y up,
 *  z their left), for an adult 1.72 m tall. */
export const REST_V = /* glsl */ `${HEAD}
attribute vec4 fig; varying vec3 vW, vC; varying float vLamp;
void J(int pose, float sd, out vec3 H, out vec3 S, out vec3 h0, out vec3 h1, out vec3 K, out vec3 F, out vec3 E, out vec3 W){
  if(pose==0){ H=vec3(0.,.12,0.); S=vec3(-.14,.64,0.); h0=vec3(-.15,.67,0.); h1=vec3(-.19,.91,0.); K=vec3(.44,.13,.1*sd); F=vec3(.88,.07,.11*sd); E=vec3(-.24,.4,.23*sd); W=vec3(-.33,.1,.24*sd); }
  else if(pose==1){ H=vec3(0.,.12,0.); S=vec3(.02,.66,0.); h0=vec3(.03,.69,0.); h1=vec3(.04,.93,0.); K=vec3(.26,.12,.34*sd); F=vec3(.16,.07,-.14*sd); E=vec3(.1,.42,.25*sd); W=vec3(.26,.24,.27*sd); }
  else if(pose==2){ H=vec3(0.,.12,0.); S=vec3(.04,.64,0.); h0=vec3(.06,.67,0.); h1=vec3(.1,.9,0.); K=vec3(.3,.45,.11*sd); F=vec3(.42,.06,.12*sd); E=vec3(.2,.46,.23*sd); W=vec3(.34,.44,.1*sd); }
  else if(pose==3){ H=vec3(0.,.11,0.); S=vec3(-.54,.11,0.); h0=vec3(-.6,.12,0.); h1=vec3(-.84,.13,0.); K=vec3(.45,.1,.1*sd); F=vec3(.9,.07,.11*sd); E=vec3(-.62,.14,.34*sd); W=vec3(-.74,.15,.07*sd); }
  else if(pose==4){ H=vec3(0.,.12,0.); S=vec3(-.5,.24,0.); h0=vec3(-.56,.3,0.); h1=vec3(-.76,.42,0.); K=vec3(.45,.1,.1*sd); F=sd>0.?vec3(.62,.4,.1):vec3(.85,.08,-.11); E=vec3(-.58,.05,.2*sd); W=vec3(-.78,.07,.09*sd); }
  else if(pose==5){ H=vec3(0.,.9,0.); S=vec3(0.,1.43,0.); h0=vec3(.01,1.46,0.); h1=vec3(.01,1.71,0.); K=vec3(.01,.48,.09*sd); F=vec3(0.,.04,.1*sd); E=vec3(0.,1.12,.22*sd); W=vec3(.03,.84,.21*sd); }
  else { H=vec3(0.,.9,0.); S=vec3(0.,1.43,0.); h0=vec3(.01,1.46,0.); h1=vec3(.01,1.71,0.); K=vec3(.08,.5,.1*sd); F=vec3(.02,.06,.11*sd); E=vec3(.02,1.62,.3*sd); W=vec3(.04,1.86,.27*sd); }
}
void main(){
  vec3 wp=(modelMatrix*vec4(iP.xyz,1.)).xyz;
  if(distance(wp,cameraPosition)>=uRest.x-20.*iB.y){ gl_Position=vec4(0.,0.,2.,1.); return; }
  int part=int(fig.x+.5), pose=int(iA.x+.5); float t=fig.y, sd=mod(float(part),2.)<.5?1.:-1., s=iA.y; vec2 o=fig.zw;
  vec3 H,S,h0,h1,K,F,E,W; J(pose,part<2?1.:sd,H,S,h0,h1,K,F,E,W);
  vec3 sk=skin(iB.x), top=cloth(iA.z), bot=legs(iA.w,sk), col=top, a, b; vec2 hw;
  if(part==0){ a=H; b=S; hw=vec2(.105,mix(.15,.18,t)); }
  else if(part==1){ float k=iB.z>.5?uRest.w:1.; a=h0; b=h0+(h1-h0)*k; hw=vec2(.1,.085)*k; col=t>.5?hair(fract(iA.w*5.3),sk):sk; }
  else if(part<4){ a=H+vec3(0.,0.,.085*sd); b=K; hw=vec2(mix(.08,.065,t),.07); col=bot; }
  else if(part<6){ a=K; b=F; hw=vec2(mix(.06,.045,t),.05); col=bot; }
  else if(part<8){ a=S+vec3(0.,-.03,.19*sd); b=E; hw=vec2(.045); }
  else { a=E; b=W; hw=vec2(.04); col=iB.x>.5?top:sk; }
  vec3 u=normalize(b-a+vec3(0.,1e-5,0.)), ref=abs(u.z)<.9?vec3(0.,0.,1.):vec3(1.,0.,0.), n=normalize(cross(u,ref)), m=cross(n,u);
  vec3 q=(mix(a,b,t)+n*o.x*hw.x+m*o.y*hw.y)*s;
  vec3 Fw=vec3(cos(iP.w),0.,sin(iP.w)), Lw=vec3(Fw.z,0.,-Fw.x);
  vec3 p=wp+Fw*q.x+vec3(0.,q.y,0.)+Lw*q.z;
  vC=col; vLamp=iB.w; vW=p; gl_Position=projectionMatrix*viewMatrix*vec4(p,1.);
}`;
export const REST_F = /* glsl */ `
varying vec3 vW, vC; varying float vLamp;
void main(){
  vec3 N=normalize(cross(dFdx(vW),dFdy(vW))); if(dot(N,cameraPosition-vW)<0.) N=-N;
  vec3 c=lit(vC,N,vW,1.)+vC*vec3(1.,.72,.45)*vLamp*uLamps*1.1;
  gl_FragColor=vec4(fog(c,vW,cameraPosition),1.);
}`;

/** A mark: a card facing the eye, as tall as the pose (a lying person's is low and as long as they lie across the view), banded
 *  head, top and legs; never smaller than uRest.z pixels, and as much fainter when it would be. */
export const REST_MARK_V = /* glsl */ `${HEAD}
varying vec2 vUv; varying vec3 vW, vC0, vC1, vC2, vRt, vTc; varying float vAl, vLamp, vLie;
void main(){
  vec3 wp=(modelMatrix*vec4(iP.xyz,1.)).xyz; float d=distance(wp,cameraPosition), px=d*uPx;
  if(d<uRest.x-20.*iB.y||d>uRest.y){ gl_Position=vec4(0.,0.,2.,1.); return; }
  int pose=int(iA.x+.5); float s=iA.y, H=tall(pose)*s; bool lie=pose==3||pose==4;
  vec3 toC=cameraPosition-wp; vTc=normalize(vec3(toC.x,0.,toC.z)+1e-5); vRt=vec3(vTc.z,0.,-vTc.x);
  vec3 Fw=vec3(cos(iP.w),0.,sin(iP.w)); float across=dot(Fw,vRt);
  float w=(lie?.4+1.35*abs(across):pose>=5?.5:.62)*s, Hd=max(H,uRest.z*px), Wd=max(w*Hd/H,px);
  vAl=clamp(H*H/(Hd*Hd),0.,1.)*clamp(w*Hd/H/Wd,0.,1.)*smoothstep(uRest.y,uRest.y*.8,d);
  vec3 sk=skin(iB.x); vC0=cloth(iA.z); vC1=legs(iA.w,sk); vC2=mix(sk,hair(fract(iA.w*5.3),sk),.6);
  ${'' /* lying: the head at the end the person's head is, seen across the view */}
  vLie=lie?(across>0.?-1.:1.):0.; vLamp=iB.w;
  vec3 p=wp+vRt*position.x*Wd*.5+vec3(0.,position.y*Hd,0.);
  vUv=position.xy; vW=p; gl_Position=projectionMatrix*viewMatrix*vec4(p,1.);
}`;
export const REST_MARK_F = /* glsl */ `
uniform float uA2C; varying vec2 vUv; varying vec3 vW, vC0, vC1, vC2, vRt, vTc; varying float vAl, vLamp, vLie;
void main(){
  float y=vUv.y, x=abs(vUv.x), al=vAl, e=vUv.x*vLie;
  float dz=fract(52.9829*fract(dot(gl_FragCoord.xy,vec2(.06711056,.00583715))));
  if(uA2C<.5){ if(al<dz) discard; al=1.; }
  vec3 alb=vLie!=0.?(e>.72?vC2:e>-.1?vC0:vC1):(y>.8?vC2:y>.42?vC0:vC1);
  vec3 N=normalize(vRt*vUv.x*.75+vTc*sqrt(max(1.-x*x,0.))+vec3(0.,.3,0.));
  vec3 c=lit(alb,N,vW,mix(.6,1.,y))+alb*vec3(1.,.72,.45)*vLamp*uLamps*1.1;
  gl_FragColor=vec4(fog(c,vW,cameraPosition),al);
}`;

/** A shadow on the ground from each person near the eye, drawn by multiplying what is under it: from a seated or standing
 *  person a quad away from the sun, from one lying a patch under them. None where the ground is in a building's or a cloud's
 *  shade, none under SHADOW_PX pixels tall. */
export const REST_SHADOW_V = /* glsl */ `${HEAD}
varying vec3 vW; varying float vK, vY;
void main(){
  vec3 wp=(modelMatrix*vec4(iP.xyz,1.)).xyz; float d=distance(wp,cameraPosition), px=d*uPx; int pose=int(iA.x+.5); float s=iA.y, H=tall(pose)*s, ph=(pose==3||pose==4?.9*s:H)/px;
  if(uSunDir.y<.03||ph<${SHADOW_PX.toFixed(1)}||d>uFocusDist*3.){ gl_Position=vec4(0.,0.,2.,1.); return; }
  vec2 sh=-uSunDir.xz/max(uSunDir.y,.05)*H; float sl=length(sh); if(sl>16.) sh*=16./sl;
  vec3 Fw=vec3(cos(iP.w),0.,sin(iP.w)), Lw=vec3(Fw.z,0.,-Fw.x), p;
  if(pose==3||pose==4) p=wp+Fw*mix(-.86,.9,position.y)*s+Lw*position.x*.24*s+vec3(sh.x,0.,sh.y)*.5;
  else { vec3 ac=normalize(vec3(-sh.y,0.,sh.x)+1e-5); p=wp+ac*position.x*(pose>=5?.2:.32)*s*(1.-.4*position.y)+vec3(sh.x,0.,sh.y)*position.y; }
  p.y+=.05;
  vK=.55*smoothstep(${SHADOW_PX.toFixed(1)},${(SHADOW_PX + 2).toFixed(1)},ph)*smoothstep(.03,.12,uSunDir.y)*(1.-smoothstep(uFocusDist*1.2,uFocusDist*3.,d)); vY=position.y;
  vW=p; gl_Position=projectionMatrix*viewMatrix*vec4(p,1.);
}`;
export const REST_SHADOW_F = /* glsl */ `
varying vec3 vW; varying float vK, vY;
void main(){ float k=vK*(1.-.4*vY)*shadowAt(vW,vec3(0.,1.,0.))*cloudShadow(vW); gl_FragColor=vec4(vec3(1.-k),1.); }`;

/** A rug: a plain cloth on the grass under a group, in one of a few quiet colours. iP its centre and the way it lies, iA its
 *  length, width, a hash for its colour, and a lit path's lamp. */
export const RUG_V = /* glsl */ `
attribute vec4 iP, iA; uniform float uPx; uniform vec4 uRest; varying vec3 vW, vC; varying float vLamp;
void main(){
  vec3 wp=(modelMatrix*vec4(iP.xyz,1.)).xyz; float d=distance(wp,cameraPosition);
  if(d>uRest.y||iA.x*.5/(d*uPx)<.6){ gl_Position=vec4(0.,0.,2.,1.); return; }
  vec3 Fw=vec3(cos(iP.w),0.,sin(iP.w)), Lw=vec3(Fw.z,0.,-Fw.x);
  vec3 p=wp+Fw*(position.y*2.-1.)*iA.x*.5+Lw*position.x*iA.y*.5; p.y+=.04;
  float h=iA.z; vC=h<.16?vec3(.06,.09,.2):h<.3?vec3(.33,.07,.05):h<.42?vec3(.2,.22,.1):h<.54?vec3(.52,.4,.11):h<.66?vec3(.24,.32,.44):h<.78?vec3(.58,.55,.46):h<.9?vec3(.07,.17,.1):vec3(.09,.09,.1);
  vLamp=iA.w; vW=p; gl_Position=projectionMatrix*viewMatrix*vec4(p,1.);
}`;
export const RUG_F = /* glsl */ `
varying vec3 vW, vC; varying float vLamp;
void main(){ vec3 c=lit(vC,vec3(0.,1.,0.),vW,.9)+vC*vec3(1.,.72,.45)*vLamp*uLamps*1.1; gl_FragColor=vec4(fog(c,vW,cameraPosition),1.); }`;
