/** The shaders that draw people on foot and on wheels (people.ts builds the buffers they read; docs/ACTIVE_TRAVEL_PLAN.md, "The
 *  design", part 4). Every instance is one slot: one of the places that can stand at once on a piece, a stream's stretch of a
 *  link. The vertex shader finds which place lies on the piece now, whether a person stands there (a hash under the stream's
 *  density, judged when the place came onto the link), and where; then draws it as a mark (a person-shaped card facing the
 *  eye), a figure (boxes that walk, run or pedal), or a shadow. Nothing is remembered between frames. */

/** The lattice, shared by every shader: sets fOff (nobody there), and when someone is, fP (where the person stands, in the mesh's
 *  frame), fD and fL (the way they go and their left), fKm (the place's number in the hour), fX (metres along the stream), fA
 *  (metres along the link), fKind (0 walker, 1 runner, 2 rider), fVar (a child, or a scooter), fH (height), fFade (0 at a link's
 *  end) and fLamp (the street's light at night). Its only attribute is the slot; the rest it reads from the tile's textures
 *  (people-plan.ts `Plan` says what is where). The TypeScript mirror is people-plan.ts `placeAt`: keep the two the same. */
export const LATTICE = /* glsl */ `
attribute float slot;
uniform highp sampler2D uData, uDyn; uniform vec2 uOff;
uniform float uPT,uSince,uGroup,uFar,uPx,uFocusDist; uniform vec2 uShow,uNear; uniform vec3 uNearEye,uSunDir; uniform vec4 uLv;
uint hu(uint x){ x^=x>>16u; x*=0x7feb352du; x^=x>>15u; x*=0x846ca68bu; x^=x>>16u; return x; }
float hk(float k, uint s, uint salt){ return float(hu(uint(k)^hu(s+salt)))*(1./4294967296.); }
vec4 tx(highp sampler2D t, int i){ return texelFetch(t,ivec2(i&1023,i>>10),0); }
vec3 fP, fD, fL; float fKm, fX, fA, fKind, fVar, fH, fFade, fLamp; uint fS; bool fOff;
void lattice(float M){
  int sl=int(slot+.5), si, ri; float j=float(sl&31);
  vec4 pc=tx(uData,int(uOff.x+.5)+(sl>>5)); si=int(pc.z+.5); ri=int(pc.w+.5);
  vec4 sa=tx(uData,si*2), sx=tx(uData,si*2+1), sc=tx(uDyn,si*2), sd=tx(uDyn,si*2+1);
  float sp=abs(sa.x), gap=sa.y, N=floor(sp*3600./gap+.5), J=sx.y;
  ${'' /* the lattice slides sp metres a second; its places are gap apart and N pass in an hour, so it repeats each hour */}
  float sh=N*uPT/3600., k=M*ceil((pc.x/gap-sh-J*.5)/M)+M*j;
  fKm=mod(k,N); fS=uint(sa.w*16777216.);
  float x=(k+sh+J*(hk(fKm,fS,0u)-.5))*gap; fX=x;
  ${'' /* the density when the place came onto the link, and a pulse of people off a train */}
  float te=uSince-x/sp, den=sc.x+sc.y*te; if(te>=sd.x&&te<sd.x+sd.z) den+=sd.y;
  fKind=floor(sc.z+.001); fVar=hk(fKm,fS,3u)<fract(sc.z)?1.:0.; fLamp=sc.w;
  fOff=x<pc.x||x>=pc.y||hk(fKm,fS,1u)>=den||(fKind<1.5?uShow.x:uShow.y)<.5;
  if(fOff) return;
  float L=sx.x, a=sa.x>0.?x:L-x; fA=a;
  int r=int(uOff.y+.5)+ri*4, ns=int(sx.w+.5);
  ${'' /* the stretch this place is on: the link's stretches follow one another, each ending where the next begins */}
  for(int q=1;q<64;q++){ if(q>=ns||a<=tx(uData,r+3).w) break; r+=4; }
  vec4 w0=tx(uData,r),w1=tx(uData,r+1),w2=tx(uData,r+2),w3=tx(uData,r+3),A=w0,B=w1;
  if(a>w1.w&&w2.w>w1.w){A=w1;B=w2;} if(a>w2.w&&w3.w>w2.w){A=w2;B=w3;}
  float f=clamp((a-A.w)/max(B.w-A.w,.01),0.,1.); vec3 seg=B.xyz-A.xyz;
  vec2 dh=seg.xz/max(length(seg.xz),1e-4)*sign(sa.x); fD=vec3(dh.x,0.,dh.y); fL=vec3(dh.y,0.,-dh.x);
  fP=mix(A.xyz,B.xyz,f)+fL*(sa.z+(hk(fKm,fS,2u)-.5)*sx.z);
  float fl=min(fKind>1.5?4.:1.5,L*.25); fFade=clamp(min(a,L-a)/max(fl,.01),0.,1.);
  fH=fKind>1.5?(fVar>.5?1.85:1.72):(1.62+.22*hk(fKm,fS,6u))*(fKind<.5&&fVar>.5?.68:1.);
}
${'' /* how many people one mark stands for here (decision 3): 1 up close, then 4, then 16 as a person shrinks under uLv.x and
      uLv.y pixels, each place at its own point in the hand-over */}
float level(float ph){ float lv=1.; if(uGroup>.5){ float j=1.+.3*hk(fKm,fS,4u); if(ph<uLv.x*j) lv=4.; if(ph<uLv.y*j) lv=16.; } return lv; }
${'' /* clothes: mostly dark and plain, as a city street is from above; a few colours */}
vec3 cloth(float h){ return h<.2?vec3(.022,.024,.03):h<.34?vec3(.03,.04,.075):h<.44?vec3(.07,.07,.075):h<.53?vec3(.2,.2,.21):h<.63?vec3(.6,.6,.58):h<.7?vec3(.4,.34,.26):h<.78?vec3(.07,.11,.2):h<.83?vec3(.11,.12,.07):h<.88?vec3(.3,.4,.55):h<.92?vec3(.2,.05,.05):h<.95?vec3(.5,.07,.05):h<.975?vec3(.6,.48,.12):vec3(.25,.45,.35); }
vec3 legs(float h, vec3 sk){ return h<.3?vec3(.02,.022,.026):h<.52?vec3(.05,.08,.15):h<.66?vec3(.03,.04,.07):h<.76?vec3(.38,.32,.24):h<.85?vec3(.15,.15,.16):sk; }
vec3 skin(float h){ return mix(vec3(.09,.05,.035),vec3(.52,.36,.28),h); }
vec3 hair(float h, vec3 sk){ return h<.5?vec3(.018,.014,.012):h<.75?vec3(.07,.045,.03):h<.86?vec3(.32,.24,.13):h<.94?vec3(.36,.36,.36):sk; }
vec3 helmet(float h){ return h<.3?vec3(.03):h<.55?vec3(.65):h<.7?vec3(.45,.06,.04):h<.82?vec3(.06,.12,.3):h<.9?vec3(.55,.5,.1):vec3(.2); }
`;

/** A mark: a card a person tall facing the eye, banded head, top and legs (or helmet, rider and bicycle), never smaller than
 *  uLv.z pixels; when it would be, it is drawn that size and as much fainter, so the street keeps the ink its people give it.
 *  Drawn as one point, not a quad: the vertex shader does the lattice's work once a place, not four times, and gives the square
 *  on the screen that holds the card; the fragment shader keeps the card's own pixels. */
export const MARK_V = /* glsl */ `${LATTICE}
uniform vec2 uRes; varying vec4 vSq; varying vec3 vWp, vU, vC0, vC1, vC2, vRt, vTc; varying float vAl, vLamp, vKind, vPh, vFront, vHd, vWd;
void main(){
  gl_PointSize=1.;
  lattice(float(STRIDE));
  if(fOff){ gl_Position=vec4(0.,0.,2.,1.); return; }
  vec3 wp=(modelMatrix*vec4(fP,1.)).xyz; float d=distance(wp,cameraPosition), px=d*uPx, ph=fH/px, m=max(level(ph),float(STRIDE));
  if(mod(fKm,m)>.5) fOff=true;
#if STRIDE==1
  ${'' /* up close the figure (FIG_V) draws this place instead */}
  if(uNear.x>0.&&distance(wp,uNearEye)<uNear.x-uNear.y*hk(fKm,fS,5u)) fOff=true;
#endif
  if(fOff||d>uFar){ gl_Position=vec4(0.,0.,2.,1.); return; }
  vec3 toC=cameraPosition-wp; vTc=normalize(vec3(toC.x,0.,toC.z)+1e-5); vRt=vec3(vTc.z,0.,-vTc.x);
  float w=fKind>1.5?mix(.55,fVar>.5?1.1:1.75,abs(dot(fD,vRt))):(fKind<.5&&fVar>.5?.36:.5);
  float sm=m>8.?1.45:m>2.?1.2:1., Hd=max(fH*sm,uLv.z*px), Wd=max(w*Hd/fH,px);
  vAl=clamp(m*fH*fH/(Hd*Hd),0.,1.)*clamp(w*Hd/fH/Wd,0.,1.)*smoothstep(uFar,uFar*.8,d)*fFade;
  float h1=hk(fKm,fS,7u), h2=hk(fKm,fS,8u), h3=hk(fKm,fS,9u); vec3 sk=skin(h3);
  if(fKind>1.5){ vC0=cloth(fract(h1*3.7)); vC1=vec3(.03,.032,.036); vC2=fVar>.5?hair(h2,sk):helmet(h2); }
  else { vC0=cloth(h1); vC1=legs(h2,sk); vC2=mix(sk,hair(fract(h2*5.3),sk),.6); }
  vLamp=fLamp; vKind=fKind; vPh=Hd/px; vFront=dot(fD,vTc);
  ${'' /* the card's foot and head on the screen, in pixels from its middle, its way up there and its half width; the point is
        the square that holds it */}
  mat4 pv=projectionMatrix*viewMatrix; vec4 c0=pv*vec4(wp,1.), c1=pv*vec4(wp+vec3(0.,Hd,0.),1.), cm=pv*vec4(wp+vec3(0.,Hd*.5,0.),1.);
  if(c0.w<.1||c1.w<.1){ gl_Position=vec4(0.,0.,2.,1.); return; }
  vec2 hr=.5*uRes, mid=cm.xy/cm.w*hr, b=c0.xy/c0.w*hr-mid, t=c1.xy/c1.w*hr-mid, ax=t-b; float len=max(length(ax),1e-3), hw=.5*Wd/px;
  vec2 u=ax/len, r=vec2(u.y,-u.x)*hw, e=max(max(abs(b+r),abs(b-r)),max(abs(t+r),abs(t-r))); float S=2.*max(e.x,e.y)+3.;
  vSq=vec4(b,S,len); vU=vec3(u,hw); vWp=wp; vHd=Hd; vWd=Wd; gl_PointSize=S; gl_Position=cm;
}`;
export const MARK_F = /* glsl */ `
uniform float uA2C; varying vec4 vSq; varying vec3 vWp, vU, vC0, vC1, vC2, vRt, vTc; varying float vAl, vLamp, vKind, vPh, vFront, vHd, vWd;
void main(){
  ${'' /* where this pixel is on the card: x across from -1 to 1, y up from its foot, 0, to its head, 1 */}
  vec2 o=(gl_PointCoord-.5)*vSq.z; o.y=-o.y; o-=vSq.xy;
  ${'' /* and how much of the pixel the card covers, its edges smoothed over a pixel as a quad's would be */}
  vec2 vUv=vec2(dot(o,vec2(vU.y,-vU.x))/vU.z,dot(o,vU.xy)/vSq.w);
  float cov=clamp(min(min((1.-abs(vUv.x))*vU.z,vUv.y*vSq.w),(1.-vUv.y)*vSq.w)+.5,0.,1.); if(cov<.01) discard;
  vUv=clamp(vUv,vec2(-1.,0.),vec2(1.)); vec3 vW=vWp+vRt*vUv.x*vWd*.5+vec3(0.,vUv.y*vHd,0.);
  float y=vUv.y, x=abs(vUv.x), al=vAl*cov; bool rider=vKind>1.5;
  ${'' /* a person's outline, once the mark is big enough for one to show: the head narrower than the shoulders */}
  if(vPh>7.&&((y>.86&&x>.5)||(!rider&&y<.47&&x>.8))) discard;
  float dz=fract(52.9829*fract(dot(gl_FragCoord.xy,vec2(.06711056,.00583715))));
  if(uA2C<.5){ if(al<dz) discard; al=1.; }
  vec3 alb=y>.86?vC2:y>(rider?.42:.47)?vC0:vC1;
  vec3 N=normalize(vRt*vUv.x*.75+vTc*sqrt(max(1.-x*x,0.))+vec3(0.,.3,0.));
  vec3 c=lit(alb,N,vW,mix(.6,1.,y));
  ${'' /* the street's lamps, as bright as the ground shader lights the link's street; a rider's own lamps, white ahead and red
        behind, seen from wherever the eye is */}
  c+=alb*vec3(1.,.72,.45)*vLamp*uLamps*1.1;
  if(rider&&uLamps>.01&&y>.25&&y<.5) c+=mix(vec3(1.,.05,.02)*1.6,vec3(1.,.95,.85)*2.4,smoothstep(-.3,.3,vFront))*uLamps*smoothstep(4.,1.,vPh)*1.4;
  gl_FragColor=vec4(fog(c,vW,cameraPosition),al);
}`;

/** A figure, drawn for the nearest places only (people.ts chooses them as the trees' NearTrees chooses its trees). */
export const FIG_V = /* glsl */ `${LATTICE}
attribute vec4 fig; varying vec3 vW, vC; varying float vE, vR, vFade, vLamp;
vec3 knee(vec3 h, vec3 f, float l){ vec3 m=(h+f)*.5, d=f-h; float e=sqrt(max(l*l-dot(d,d)*.25,0.)); vec3 n=normalize(vec3(d.y,-d.x,0.)+1e-5); if(n.x<0.) n=-n; return m+n*e; }
void main(){
  lattice(1.);
  if(fOff){ gl_Position=vec4(0.,0.,2.,1.); return; }
  vec3 wp=fP;
  bool rider=fKind>1.5;
#ifdef RIDER
  if(!rider) fOff=true;
#else
  if(rider) fOff=true;
#endif
  if(fOff||distance(wp,uNearEye)>=uNear.x-uNear.y*hk(fKm,fS,5u)){ gl_Position=vec4(0.,0.,2.,1.); return; }
  int part=int(fig.x+.5); float t=fig.y; vec2 o=fig.zw; vec3 a=vec3(0.), b=vec3(0.,.01,0.); vec2 hw=vec2(0.); vE=0.; vR=1.;
  float h1=hk(fKm,fS,7u), h2=hk(fKm,fS,8u), h3=hk(fKm,fS,9u), ph=hk(fKm,fS,10u)*6.2832; vec3 sk=skin(h3), top=cloth(rider?fract(h1*3.7):h1), bot=legs(h2,sk);
  bool child=!rider&&fKind<.5&&fVar>.5, runner=fKind>.5&&!rider, scoot=rider&&fVar>.5; float s=rider?1.:fH/1.72;
  vec3 col=top, q; float lean=0.;
  if(!rider){
    float w=fX/(runner?1.9:1.45)*6.2832+ph, sw=sin(w), A=runner?.7:.36, B=runner?.55:.3; lean=runner?.17:.02;
    if(part==0){ a=vec3(0.,.88,0.); b=vec3(0.,1.43,0.); hw=vec2(.105,mix(.15,.18,t)); }
    else if(part==1){ a=vec3(.01,1.46,0.); b=vec3(.01,1.71,0.); hw=vec2(.1,.085)*(child?1.25:1.); col=t>.5?hair(fract(h2*5.3),sk):sk; }
    else if(part<4){ float sd=part==2?1.:-1., th=A*sw*sd; a=vec3(0.,.9,.085*sd); b=a+.9*vec3(sin(th),-cos(th),0.); hw=vec2(mix(.075,.05,t),.065); col=bot; }
    else { float sd=part==4?1.:-1., th=-B*sw*sd+(runner?.6:0.); a=vec3(0.,1.40,.2*sd); b=a+(runner?.48:.62)*vec3(sin(th),-cos(th),0.); hw=vec2(.045); col=h3>.5?top:(t>.5?sk:top); }
    if(runner) { a.y+=.04*abs(sw); b.y+=.04*abs(sw); }
  } else {
    float cr=fX/4.6*6.2832+ph; vec3 hip=scoot?vec3(0.,1.,0.):vec3(-.12,.95,0.), sh=scoot?vec3(.06,1.5,0.):vec3(.22,1.38,0.), bar=scoot?vec3(.4,1.05,0.):vec3(.46,1.,0.);
    if(part==0){ a=hip; b=sh; hw=vec2(.11,.16); }
    else if(part==1){ a=sh+vec3(.05,.06,0.); b=a+vec3(.03,.22,0.); hw=vec2(.11,.09); col=scoot?mix(sk,hair(h2,sk),t):mix(sk,helmet(h2),t); }
    else if(part<6){
      float sd=mod(float(part),2.)<.5?1.:-1., c=cr+(sd>0.?0.:3.1416); vec3 z=vec3(0.,0.,.1*sd);
      vec3 ft=scoot?vec3(sd>0.?-.08:.14,.13,0.):vec3(0.,.3,0.)+.17*vec3(cos(c),sin(c),0.), kn=knee(hip,ft,.47);
      if(part<4){ a=hip+z; b=kn+z; hw=vec2(mix(.075,.06,t),.07); } else { a=kn+z; b=ft+z; hw=vec2(.05,.05); } col=bot;
    }
    else if(part<8){ float sd=part==6?1.:-1.; a=sh+vec3(0.,0.,.17*sd); b=bar+vec3(0.,0.,.2*sd); hw=vec2(.045); }
    else if(part<13){
      ${'' /* the frame, or a scooter's deck and stem */}
      vec3 R=vec3(-.52,.34,0.), F=vec3(.52,.34,0.), Bb=vec3(0.,.28,0.), S=vec3(-.14,.86,0.), H=vec3(.38,.9,0.);
      if(scoot){ if(part==8){ a=vec3(-.42,.11,0.); b=vec3(.34,.11,0.); hw=vec2(.03,.08); } else if(part==12){ a=vec3(.42,.12,0.); b=vec3(.4,1.05,0.); hw=vec2(.025); } else hw=vec2(0.); }
      else { if(part==8){a=R;b=Bb;} else if(part==9){a=Bb;b=S;} else if(part==10){a=Bb;b=H;} else if(part==11){a=S;b=H;} else {a=F;b=H;} hw=vec2(.022); }
      col=mix(vec3(.025),cloth(fract(h3*7.1)),.35);
    }
    else if(part<15){ float r=scoot?.11:.34; vec3 c0=vec3((part==13?-1.:1.)*(scoot?.42:.52),r,0.); q=c0+vec3(o.x,o.y,0.)*r; vR=length(o); col=vec3(.02); }
    else { bool fr=part==15; a=fr?(scoot?vec3(.41,.95,0.):vec3(.45,.93,0.)):(scoot?vec3(-.4,.18,0.):vec3(-.22,.8,0.)); b=a+vec3(.03,0.,0.); hw=vec2(.035); vE=fr?1.:2.; col=fr?vec3(.9):vec3(.5,.03,.02); }
  }
  if(part<13||part>14){ vec3 u=normalize(b-a+vec3(0.,1e-5,0.)), z=vec3(0.,0.,1.), n=normalize(cross(u,z)); q=mix(a,b,t)+n*o.x*hw.x+z*o.y*hw.y; }
  q.x+=q.y*lean; q*=s;
  vec3 p=wp+fD*q.x+vec3(0.,q.y,0.)+fL*q.z;
  vC=col; vFade=fFade; vLamp=fLamp; vW=p; gl_Position=projectionMatrix*viewMatrix*vec4(p,1.);
}`;
export const FIG_F = /* glsl */ `
uniform float uA2C; varying vec3 vW, vC; varying float vE, vR, vFade, vLamp;
void main(){
  if(vR<.74) discard;
  float dz=fract(52.9829*fract(dot(gl_FragCoord.xy,vec2(.06711056,.00583715)))); if(vFade<dz) discard;
  vec3 N=normalize(cross(dFdx(vW),dFdy(vW))); if(dot(N,cameraPosition-vW)<0.) N=-N;
  vec3 c=lit(vC,N,vW,1.)+vC*vec3(1.,.72,.45)*vLamp*uLamps*1.1;
  if(vE>.5) c+=(vE<1.5?vec3(1.,.95,.85)*3.:vec3(1.,.05,.02)*2.)*uLamps;
  gl_FragColor=vec4(fog(c,vW,cameraPosition),1.);
}`;

/** A shadow on the ground from each person standing up close, drawn by multiplying what is under it: thin across the sun for
 *  one on foot, a bicycle's length along their way for a rider, long when the sun is low. None where the ground is already in
 *  a building's or a cloud's shade, none for a mark that stands for several. Like a mark, one point a place: the vertex shader
 *  puts the shadow's frame on the screen (its root, its breadth and its length, in pixels), the fragment shader keeps the
 *  pixels that fall inside it and finds where on the ground each one is. */
export const SHADOW_V = /* glsl */ `${LATTICE}
uniform vec2 uRes; varying vec4 vJ; varying vec3 vO, vB, vS; varying vec2 vQ; varying float vK, vSz;
void main(){
  gl_PointSize=1.;
  lattice(float(STRIDE));
  if(fOff){ gl_Position=vec4(0.,0.,2.,1.); return; }
  vec3 wp=(modelMatrix*vec4(fP,1.)).xyz; float d=distance(wp,cameraPosition), px=d*uPx, ph=fH/px;
  if(level(ph)>1.||float(STRIDE)>1.) fOff=true;
  if(fOff||uSunDir.y<.03||ph<1.2){ gl_Position=vec4(0.,0.,2.,1.); return; }
  vec2 s=-uSunDir.xz/max(uSunDir.y,.05)*fH; float sl=length(s); if(sl>30.) s*=30./sl;
  vec3 b=fKind>1.5?fD*(fVar>.5?.45:.85):normalize(vec3(-s.y,0.,s.x)+1e-5)*.2, sv=vec3(s.x,0.,s.y), o=wp+vec3(0.,.06,0.);
  vK=.55*fFade*smoothstep(1.2,3.,ph)*smoothstep(.03,.12,uSunDir.y)*(1.-smoothstep(uFocusDist*1.2,uFocusDist*3.,d));
  ${'' /* a point has one depth, and polygon offset does not move it: its middle is taken towards the eye along its own line of
        sight, which leaves it where it is on the screen, by enough to clear ground rising under a long shadow */}
  vec3 pm=o+sv*.5; pm+=normalize(cameraPosition-pm)*(.5+.15*length(sv));
  mat4 pv=projectionMatrix*viewMatrix; vec4 c0=pv*vec4(o,1.), cb=pv*vec4(o+b,1.), cs=pv*vec4(o+sv,1.), cm=pv*vec4(pm,1.);
  if(vK<.004||c0.w<.1||cb.w<.1||cs.w<.1){ gl_Position=vec4(0.,0.,2.,1.); return; }
  ${'' /* in pixels from the point's middle: the root, and the frame's two ways (across, and along to the shadow's tip) */}
  vec2 hr=.5*uRes, m=cm.xy/cm.w*hr, r0=c0.xy/c0.w*hr-m, jb=cb.xy/cb.w*hr-m-r0, js=cs.xy/cs.w*hr-m-r0;
  vec2 e=max(max(abs(r0+jb),abs(r0-jb)),max(abs(r0+js+.55*jb),abs(r0+js-.55*jb))); float S=2.*max(e.x,e.y)+3.;
  vJ=vec4(jb,js); vQ=r0; vSz=S; vO=o; vB=b; vS=sv; gl_PointSize=S; gl_Position=cm;
}`;
export const SHADOW_F = /* glsl */ `
varying vec4 vJ; varying vec3 vO, vB, vS; varying vec2 vQ; varying float vK, vSz;
void main(){
  vec2 q=(gl_PointCoord-.5)*vSz; q.y=-q.y; q-=vQ;
  float det=vJ.x*vJ.w-vJ.z*vJ.y; if(abs(det)<1e-6) discard;
  float xb=(q.x*vJ.w-vJ.z*q.y)/det, y=(vJ.x*q.y-q.x*vJ.y)/det;
  ${'' /* how much of the pixel the shadow covers: its half breadth here and its length in pixels, its edges smoothed over a
        pixel, and a shadow narrower than a pixel as faint as it is narrow */}
  float ls=max(length(vJ.zw),1e-3), hw=abs(det)/ls*(1.-.45*y), L=ls+length(vJ.xy)*.2;
  float cov=clamp(min(min(hw+.5-abs(xb)/(1.-.45*clamp(y,0.,1.))*hw,2.*hw),min(y,1.-y)*L+.5),0.,1.); if(cov<.004) discard;
  y=clamp(y,0.,1.); vec3 vW=vO+vB*clamp(xb,-1.,1.)+vS*y;
  float k=cov*vK*(1.-.5*y)*shadowAt(vW,vec3(0.,1.,0.))*cloudShadow(vW); gl_FragColor=vec4(vec3(1.-k),1.);
}`;

/** The flow layer: each link a ribbon, at least 2.4 pixels wide, coloured by how many people pass it an hour now, on a log scale
 *  from one an hour to ten thousand. */
export const FLOW_V = /* glsl */ `
uniform float uPx; attribute vec4 rib; attribute float flow; varying vec3 vW; varying float vF;
void main(){
  ${'' /* rib: the across direction (x, z) and the half width in metres; position: the point on the link */}
  vec3 wp=(modelMatrix*vec4(position,1.)).xyz; float d=distance(wp,cameraPosition), hw=max(rib.z,1.2*d*uPx);
  vec3 p=wp+vec3(rib.x,0.,rib.y)*hw*rib.w; p.y+=.15; vF=flow; vW=p; gl_Position=projectionMatrix*viewMatrix*vec4(p,1.);
}`;
export const FLOW_F = /* glsl */ `
uniform vec3 uRamp[5], uRampN[5]; varying vec3 vW; varying float vF;
vec3 ramp(vec3 r[5], float f){ int i=int(f); return mix(r[i],r[min(i+1,4)],fract(f)); }
void main(){
  if(vF<0.) discard;
  float f=clamp(vF,0.,.999)*4.;
  gl_FragColor=vec4(fog(mix(ramp(uRamp,f),ramp(uRampN,f),smoothstep(.2,.8,uNight)),vW,cameraPosition),1.);
}`;
