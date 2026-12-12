import { BODY, SHADOW_PX } from './people-gl.ts';
import { palette } from './rest-figures.ts';

/** The shaders that draw people at rest (rest.ts builds the buffers; docs/active-travel/AT_REST_PLAN.md, "The drawing"). Every
 *  instance is one person the page has chosen to show (rest-plan.ts): iP their place in the tile's frame and the way they face
 *  (an angle: the way is (cos, 0, sin)); iA pose, standing height (metres), and two hashes (clothes, legs and hair); iB the
 *  skin's hash, a hash for where the figure gives way to its mark, the kind of body (figures.ts BODY_KIND: 0 adult, 1 under
 *  five, 2 school age, 3 baby) and the lamp of a lit path. Up close a figure of boxes (rest-figures.ts restGeometry), beyond
 *  uRest.x a card (as the walkers' marks), none beyond uRest.y; shadows near the eye. A pram (pose 7) is R's (people-gl.ts
 *  `pramBox`), at its handle. */

const HEAD = /* glsl */ `
attribute vec4 iP, iA, iB;
uniform float uPx, uFocusDist, uLamps; uniform vec3 uSunDir;
${'' /* x: the figures' reach, metres; y: the marks' farthest; z: the smallest a mark is drawn, pixels */}
uniform vec4 uRest;
${palette()}
${BODY}
${'' /* how high a pose stands, metres, for body k of height h: standing its height, sitting its seat, torso, neck and head, lying a little over its depth; a pram 1 m */}
float tallAt(int pose, int k, float h){ if(pose==7) return 1.; Body B=body(k); return pose>=5?h:pose>=3?2.8*B.torsoHw.x*h:(B.seat+B.torso+B.neck+B.head)*h; }
${'' /* clothes, legs and the face's colour: a child dressed as the walkers' children, a baby all of a piece; a pram its own */}
void dress(int pose, int k, out vec3 top, out vec3 bot, out vec3 head){
  vec3 sk=skin(iB.x);
  if(pose==7){ top=pram(iA.z); bot=vec3(.02); head=top*.7; return; }
  top=k>0?kidCloth(iA.z):cloth(iA.z); bot=k==3?top:k>0?(fract(iA.w*1.7)>.6?sk:kidCloth(fract(iA.w*3.1))):legs(iA.w,sk); head=mix(sk,hair(fract(iA.w*5.3),sk),.6);
}
`;

/** A figure: each of the ten boxes runs between two joints of the pose, in the person's own frame (x the way they face, y up,
 *  z their left). J gives the joints for an adult 1.72 m tall; a body of another kind or height keeps each bone's direction
 *  and takes its length from the body (R's recipe, docs/active-travel/handoff-drawing.md, "The bodies"): the hip at the
 *  body's seat (lying, its depth; standing, its legs), then the torso, neck and head, the thighs and shins from the hips, the
 *  arms from the shoulders, each its share of the height long, and every half-thickness the body's. */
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
  int part=int(fig.x+.5), pose=int(iA.x+.5), k=int(iB.z+.5); float t=fig.y, sd=mod(float(part),2.)<.5?1.:-1., h=iA.y; vec2 o=fig.zw;
  vec3 sk=skin(iB.x), top, bot, hd, col, a=vec3(0.), b=vec3(0.); vec2 hw=vec2(0.); dress(pose,k,top,bot,hd); col=top;
  if(pose==7){
    ${'' /* a pram parked: R's five boxes; the figure's other five fold away to a point */}
    if(part<5){ pramBox(part,a,b,hw); col=part==1?top:part==2?hd:part==0?vec3(.03):bot; }
  } else {
    vec3 H,S,h0,h1,K,F,E,W; J(pose,part<2?1.:sd,H,S,h0,h1,K,F,E,W);
    Body B=body(k);
    vec3 dT=normalize(S-H), Hb=vec3(0.,pose>=5?(B.foot+B.shin+B.thigh)*h:pose>=3?B.torsoHw.x*h:B.seat*h,0.), Sb=Hb+dT*B.torso*h;
    if(part==0){ a=Hb; b=Sb; hw=vec2(B.torsoHw.x,mix(B.torsoHw.y,B.torsoHw.z,t))*h; }
    else if(part==1){ a=Sb+normalize(h0-S)*B.neck*h; b=a+normalize(h1-h0)*B.head*h; hw=B.headHw*h; col=t>.5?hair(fract(iA.w*5.3),sk):sk; }
    else if(part<6){
      vec3 hip=H+vec3(0.,0.,.085*sd), Hs=Hb+vec3(0.,0.,B.hipOut*h*sd), Kb=Hs+normalize(K-hip)*B.thigh*h;
      if(part<4){ a=Hs; b=Kb; hw=vec2(mix(B.thighHw.x,B.thighHw.y,t),B.thighHw.z)*h; }
      ${'' /* the ankle no lower than the pose's, for the height: a shorter shin on the adult's line can reach into the ground */}
      else { a=Kb; b=Kb+normalize(F-K)*B.shin*h; b.y=max(b.y,F.y*h/1.72); hw=vec2(mix(B.shinHw.x,B.shinHw.y,t),B.shinHw.z)*h; }
      col=bot;
    } else {
      vec3 sh=S+vec3(0.,-.03,.19*sd), Sh=Sb-dT*B.shoulderDrop*h+vec3(0.,0.,B.shoulderOut*h*sd), Eb=Sh+normalize(E-sh)*B.upperArm*h;
      if(part<8){ a=Sh; b=Eb; hw=vec2(B.armHw.x*h); }
      else { a=Eb; b=Eb+normalize(W-E)*B.forearm*h; hw=vec2(B.armHw.y*h); col=iB.x>.5?top:sk; }
    }
  }
  vec3 u=normalize(b-a+vec3(0.,1e-5,0.)), ref=abs(u.z)<.9?vec3(0.,0.,1.):vec3(1.,0.,0.), n=normalize(cross(u,ref)), m=cross(n,u);
  vec3 q=mix(a,b,t)+n*o.x*hw.x+m*o.y*hw.y;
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
  int pose=int(iA.x+.5), k=int(iB.z+.5); float h=iA.y, s=pose==7?1.:h/1.72, H=tallAt(pose,k,h); bool lie=pose==3||pose==4;
  vec3 toC=cameraPosition-wp; vTc=normalize(vec3(toC.x,0.,toC.z)+1e-5); vRt=vec3(vTc.z,0.,-vTc.x);
  vec3 Fw=vec3(cos(iP.w),0.,sin(iP.w)); float across=dot(Fw,vRt); if(pose==7) wp+=Fw*.4;
  float w=(lie?.4+1.35*abs(across):pose==7?.65:pose>=5?.5:.62)*s, Hd=max(H,uRest.z*px), Wd=max(w*Hd/H,px);
  vAl=clamp(H*H/(Hd*Hd),0.,1.)*clamp(w*Hd/H/Wd,0.,1.)*smoothstep(uRest.y,uRest.y*.8,d);
  vec3 c0, c1, c2; dress(pose,k,c0,c1,c2); vC0=c0; vC1=c1; vC2=c2;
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
  vec3 wp=(modelMatrix*vec4(iP.xyz,1.)).xyz; float d=distance(wp,cameraPosition), px=d*uPx; int pose=int(iA.x+.5), k=int(iB.z+.5);
  float h=iA.y, s=pose==7?1.:h/1.72, H=tallAt(pose,k,h), ph=(pose==3||pose==4?.9*s:H)/px;
  if(uSunDir.y<.03||ph<${SHADOW_PX.toFixed(1)}||d>uFocusDist*3.){ gl_Position=vec4(0.,0.,2.,1.); return; }
  vec2 sh=-uSunDir.xz/max(uSunDir.y,.05)*H; float sl=length(sh); if(sl>16.) sh*=16./sl;
  vec3 Fw=vec3(cos(iP.w),0.,sin(iP.w)), Lw=vec3(Fw.z,0.,-Fw.x), p; if(pose==7) wp+=Fw*.4;
  if(pose==3||pose==4) p=wp+Fw*mix(-.86,.9,position.y)*s+Lw*position.x*.24*s+vec3(sh.x,0.,sh.y)*.5;
  else { vec3 ac=normalize(vec3(-sh.y,0.,sh.x)+1e-5); p=wp+ac*position.x*(pose==7?.27:pose>=5?.2:.32)*s*(1.-.4*position.y)+vec3(sh.x,0.,sh.y)*position.y; }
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
