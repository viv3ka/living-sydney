/** The shaders that draw people on foot and on wheels (people.ts builds the buffers they read; docs/ACTIVE_TRAVEL_PLAN.md, "The
 *  design", part 4). Every instance is one slot: one of the places that can stand at once on a piece, a stream's stretch of a
 *  link. The vertex shader finds which place lies on the piece now, whether a person stands there (a hash under the stream's
 *  density, judged when the place came onto the link), and where; then draws it as a mark (a person-shaped card facing the
 *  eye), a figure (boxes that walk, run or pedal), or a shadow. Nothing is remembered between frames. */

import { AWAY, CRANK, STEP } from './figures.ts';
import { CARD, CARDS, ROWS } from './folk/deck-gl.ts';
const F3 = (x: number) => x.toFixed(3);
/** A colour picked from a list by a number from 0 to 1: `cuts` are where one colour gives way to the next. Written as a table
 *  and a count of the cuts passed, which costs a vertex a few operations where a chain of comparisons costs one a colour. `past`
 *  is what to give beyond the last cut when that is not in the table (a bald head's skin). */
function pal(name: string, args: string, cuts: number[], cols: string[], past?: string) {
  const n = cols.length, f = (x: number) => x.toFixed(3), sums: string[] = [];
  for (let i = 0; i < cuts.length; i += 4) { const c = cuts.slice(i, i + 4); while (c.length < 4) c.push(2); sums.push(`dot(step(vec4(${c.map(f).join(',')}),vec4(h)),vec4(1.))`); }
  const at = `${name}_C[int(min(i,${n - 1}.)+.5)]`;
  return `const vec3 ${name}_C[${n}]=vec3[${n}](${cols.join(',')});\nvec3 ${name}(${args}){ float i=${sums.join('+')}; return ${past ? `i>${n - 0.5}?${past}:${at}` : at}; }`;
}
/** What people wear and look like, by a hash: shared with those who sit (seats.ts). */
export const CLOTHES = /* glsl */ `
#ifdef DARK
${'' /* a city that dresses dark and covers up (Melbourne: docs/melbourne/clothes.md): black, charcoal and navy on most, then grey and
      white, denim, olive, wine, camel, forest and rust, and the same work shirts. Dark first, for the children pass over it. No
      black is quite black, or a figure would lose its shape. */}
${pal('cloth', 'float h', [.2, .34, .45, .55, .62, .7, .77, .81, .85, .88, .91, .94, .96, .98], ['vec3(.022,.022,.026)', 'vec3(.04,.04,.046)', 'vec3(.09,.092,.1)', 'vec3(.035,.05,.095)', 'vec3(.24,.24,.25)', 'vec3(.58,.57,.54)', 'vec3(.13,.2,.31)', 'vec3(.1,.11,.06)', 'vec3(.17,.03,.045)', 'vec3(.4,.27,.14)', 'vec3(.045,.11,.085)', 'vec3(.38,.13,.05)', 'vec3(.36,.5,.55)', 'vec3(.75,.24,.03)', 'vec3(.62,.7,.08)'])}
${pal('legs', 'float h, vec3 sk', [.38, .56, .68, .8, .87, .92, .96], ['vec3(.024,.024,.028)', 'vec3(.045,.06,.1)', 'vec3(.085,.087,.095)', 'vec3(.12,.18,.3)', 'vec3(.1,.11,.06)', 'vec3(.34,.28,.19)', 'vec3(.5,.48,.43)', 'vec3(.16,.04,.05)'])}
${'' /* half in skirts, as many long as short, and opaque tights under half of the short; of the other half, and of riders, four in
      trousers to one in shorts (Viveka, 2 January 2027). Three skirts in ten are a dress, the top's colour. */}
float wear(float h){ float w=fract(h*16.); return w<.4?0.:w<.5?1.:w<.625?3.:w<.75?2.:4.; }
bool oneDress(float w, float h){ return w>1.5&&fract(h*57.)<.3; }
const float RIDE_SHORTS=.2;
${'' /* who wears a hat on foot */}
bool hatted(float h, bool child){ return fract(h*29.3)<(child?.55:.12); }
${'' /* a child is dressed from the list past its blacks */}
float picked(float h, bool child){ return child?.45+.55*h:h; }
${'' /* of a sleeve from 0 to 1: up to x short, up to y none at all, the rest long */}
${'' /* caps, the dark ones first */}
${pal('capCol', 'float h', [.4, .64, .8, .9, .95], ['vec3(.03,.03,.034)', 'vec3(.045,.06,.13)', 'vec3(.06,.075,.05)', 'vec3(.56,.55,.52)', 'vec3(.45,.38,.27)', 'vec3(.36,.46,.55)'])}
${'' /* of brimmed hats, how many are straw; of shoes, how many white (Viveka, 2 January 2027, as the caps) */}
const float STRAW=.2, WHITE_SHOES=.2;
const vec2 SLEEVE=vec2(.44,.5), SLEEVE_R=vec2(.5,.54);
#else
${'' /* clothes for a warm, bright city: whites, pale blues and sand before the dark, a few colours, and the orange and yellow
      of work shirts made to be seen */}
${pal('cloth', 'float h', [.2, .3, .39, .48, .55, .62, .68, .73, .78, .83, .87, .91, .94, .97], ['vec3(.62,.62,.6)', 'vec3(.38,.5,.64)', 'vec3(.4,.4,.41)', 'vec3(.05,.07,.14)', 'vec3(.025,.027,.033)', 'vec3(.5,.42,.3)', 'vec3(.1,.1,.11)', 'vec3(.58,.38,.4)', 'vec3(.36,.55,.46)', 'vec3(.62,.52,.2)', 'vec3(.5,.08,.06)', 'vec3(.12,.3,.36)', 'vec3(.75,.24,.03)', 'vec3(.62,.7,.08)', 'vec3(.22,.16,.32)'])}
${pal('legs', 'float h, vec3 sk', [.2, .38, .52, .66, .78, .87, .94], ['vec3(.05,.07,.13)', 'vec3(.42,.36,.26)', 'vec3(.03,.032,.038)', 'vec3(.12,.18,.3)', 'vec3(.2,.2,.21)', 'vec3(.13,.14,.08)', 'vec3(.55,.55,.53)', 'vec3(.3,.1,.1)'])}
${'' /* of 27 in trousers and 60 in shorts before there were skirts, a fifth of the first now in long skirts and half of the second in
      short, a fifth of those over opaque tights (Viveka, 2 January 2027); 13 in a short dress. Riders mostly ride in shorts. */}
float wear(float h){ float w=fract(h*16.); return w<.216?0.:w<.27?4.:w<.57?1.:w<.63?3.:w<.87?2.:5.; }
bool oneDress(float w, float h){ return w>4.5; }
const float RIDE_SHORTS=.75;
${'' /* who wears a hat on foot */}
bool hatted(float h, bool child){ return fract(h*29.3)<(child?.55:.2); }
float picked(float h, bool child){ return h; }
${'' /* caps, the dark ones first */}
${pal('capCol', 'float h', [.28, .5, .6, .8, .92], ['vec3(.03,.03,.034)', 'vec3(.045,.06,.13)', 'vec3(.06,.075,.05)', 'vec3(.56,.55,.52)', 'vec3(.45,.38,.27)', 'vec3(.36,.46,.55)'])}
const float STRAW=.8, WHITE_SHOES=.6;
const vec2 SLEEVE=vec2(.62,.82), SLEEVE_R=vec2(.7,.8);
#endif
${'' /* what is worn below the waist: 0 trousers, 1 shorts, 2 a short skirt, 3 one over opaque tights, 4 a long skirt, 5 a short dress.
      Runners and riders wear no skirts. */}
float wearLegs(float h, bool rider, bool runner){ if(rider) return fract(h*16.)<RIDE_SHORTS?1.:0.; float w=wear(h); return runner&&w>1.5?(w>3.5&&w<4.5?0.:1.):w; }
const vec3 TIGHTS=vec3(.024,.024,.028);
${'' /* a hat's colour: half of them are caps, and the rest brimmed, of straw or black felt */}
bool capped(float h2){ return fract(h2*43.)<.5; }
vec3 hatCol(float h1, float h2){ float h=fract(h1*71.); return capped(h2)?capCol(h):h<STRAW?vec3(.55,.45,.27):vec3(.03,.03,.034); }
${'' /* FIG_F works the same skin out again from the same number: keep the two alike */}
vec3 skin(float h){ return mix(vec3(.09,.05,.035),vec3(.52,.36,.28),h); }
${pal('hair', 'float h, vec3 sk', [.5, .75, .86, .94], ['vec3(.018,.014,.012)', 'vec3(.07,.045,.03)', 'vec3(.32,.24,.13)', 'vec3(.2,.2,.2)'], 'sk')}
${pal('helmet', 'float h', [.3, .55, .7, .82, .9], ['vec3(.03)', 'vec3(.65)', 'vec3(.45,.06,.04)', 'vec3(.06,.12,.3)', 'vec3(.55,.5,.1)', 'vec3(.2)'])}
`;

/** The lattice, shared by every shader: sets fOff (nobody there), and when someone is, fP (where the person stands, in the mesh's
 *  frame), fD and fL (the way they go and their left), fKm (the place's number in the hour), fX (metres along the stream), fA
 *  (metres along the link), fKind (0 walker, 1 runner, 2 rider, 3 a rider walking the bicycle), fVar (a child, or a scooter), fH (height), fFade (0 at a link's
 *  end) and fLamp (the street's light at night). Its only attribute is the slot; the rest it reads from the tile's textures
 *  (people-plan.ts `Plan` says what is where). The TypeScript mirror is people-plan.ts `placeAt`: keep the two the same. */
export const LATTICE = /* glsl */ `
attribute float slot;
uniform highp sampler2D uData, uDyn;
${'' /* PAGED (people.ts, peopleLean): a page holds many tiles' data, and a mesh says where its tile's lies in what is otherwise the
      identity of its matrix: its first stream's texel in uData and in uDyn, its first piece's and its first stretch's. So one tile
      after another draws with no uniform but that matrix, which three.js sets for every mesh. Its fourth column is its place. */}
#ifdef PAGED
#define BASE int(modelMatrix[0].x+.5)
#define DYN int(modelMatrix[0].y+.5)
#define OFF modelMatrix[1].xy
#define PLACED(p) ((p)+modelMatrix[3].xyz)
#else
uniform vec2 uOff;
#define BASE 0
#define DYN 0
#define OFF uOff
#define PLACED(p) (modelMatrix*vec4(p,1.)).xyz
#endif
uniform float uPT,uSince,uGroup,uFar,uPx,uFocusDist; uniform vec2 uShow,uNear; uniform vec3 uNearEye,uSunDir; uniform vec4 uLv;
uint hu(uint x){ x^=x>>16u; x*=0x7feb352du; x^=x>>15u; x*=0x846ca68bu; x^=x>>16u; return x; }
float hk(float k, uint s, uint salt){ return float(hu(uint(k)^hu(s+salt)))*(1./4294967296.); }
vec4 tx(highp sampler2D t, int i){ return texelFetch(t,ivec2(i&1023,i>>10),0); }
vec3 fP, fD, fL; float fKm, fX, fA, fKind, fVar, fH, fFade, fLamp, fSl, fDeck; uint fS; bool fOff;
void lattice(float M){
  int sl=int(slot+.5), si, ri; float j=float(sl&31);
  vec4 pc=tx(uData,int(OFF.x+.5)+(sl>>5)); si=int(pc.z+.5); ri=int(pc.w+.5);
  vec4 sa=tx(uData,BASE+si*2), sx=tx(uData,BASE+si*2+1), sc=tx(uDyn,DYN+si*2), sd=tx(uDyn,DYN+si*2+1);
  float sp=abs(sa.x), gap=sa.y, N=floor(sp*3600./gap+.5), J=sx.y;
  ${'' /* the lattice slides sp metres a second; its places are gap apart and N pass in an hour, so it repeats each hour */}
  float sh=N*uPT/3600., k=M*ceil((pc.x/gap-sh-J*.5)/M)+M*j;
  fKm=mod(k,N); fS=uint(sa.w*16777216.);
  float x=(k+sh+J*(hk(fKm,fS,0u)-.5))*gap; fX=x;
  ${'' /* the density when the place came onto the link, and a pulse of people off a train */}
  float te=uSince-x/sp, den=sc.x+sc.y*te; if(te>=sd.x&&te<sd.x+sd.z) den+=sd.y;
  fKind=floor(sc.z+.001); fVar=hk(fKm,fS,3u)<fract(sc.z)?1.:0.; fLamp=sc.w; fDeck=sd.w;
  fOff=x<pc.x||x>=pc.y||hk(fKm,fS,1u)>=den||(fKind<1.5?uShow.x:uShow.y)<.5;
  if(fOff) return;
  float L=sx.x, a=sa.x>0.?x:L-x; fA=a;
  int r=int(OFF.y+.5)+ri*4, lo=0, hi=int(sx.w+.5)-1;
  ${'' /* the stretch this place is on: the link's stretches follow one another, each ending where the next begins, so the
        first whose end is at or beyond the place, found by halving (to 4,096 stretches; people-plan.ts placeAt is the same) */}
  for(int it=0;it<12;it++){ if(lo>=hi) break; int mid=(lo+hi)/2; if(a<=tx(uData,r+mid*4+3).w) hi=mid; else lo=mid+1; }
  r+=lo*4;
  vec4 w0=tx(uData,r),w1=tx(uData,r+1),w2=tx(uData,r+2),w3=tx(uData,r+3),A=w0,B=w1;
  if(a>w1.w&&w2.w>w1.w){A=w1;B=w2;} if(a>w2.w&&w3.w>w2.w){A=w2;B=w3;}
  float f=clamp((a-A.w)/max(B.w-A.w,.01),0.,1.); vec3 seg=B.xyz-A.xyz;
  vec2 dh=seg.xz/max(length(seg.xz),1e-4)*sign(sa.x); fD=vec3(dh.x,0.,dh.y); fL=vec3(dh.y,0.,-dh.x); fSl=clamp(seg.y/max(length(seg.xz),.5)*sign(sa.x),-.3,.3);
  fP=mix(A.xyz,B.xyz,f)+fL*(sa.z+(hk(fKm,fS,2u)-.5)*sx.z);
  float fl=min(fKind>1.5?4.:1.5,L*.25); fFade=clamp(min(a,L-a)/max(fl,.01),0.,1.);
  fH=fKind>1.5?(fVar>.5?1.85:1.72):(1.62+.22*hk(fKm,fS,6u))*(fKind<.5&&fVar>.5?.68:1.);
}
${'' /* how many people one mark stands for here (decision 3): 1 up close, then 4, then 16 as a person shrinks under uLv.x and
      uLv.y pixels, each place at its own point in the hand-over */}
float level(float ph){ float lv=1.; if(uGroup>.5){ float j=1.+.3*hk(fKm,fS,4u); if(ph<uLv.x*j) lv=4.; if(ph<uLv.y*j) lv=16.; } return lv; }
${CLOTHES}`;

/** A mark: a card a person tall facing the eye, banded head, top and legs (or helmet, rider and bicycle, each in its own outline), never smaller than
 *  uLv.z pixels; when it would be, it is drawn that size and as much fainter, so the street keeps the ink its people give it. */
export const MARK_V = /* glsl */ `${LATTICE}
#ifdef FOLK
${CARD}#endif
varying vec2 vUv; varying vec3 vW, vC0, vC1, vC2, vRt, vTc; varying float vAl, vLamp, vKind, vPh, vFront, vSide, vVar, vHalf;
void main(){
  lattice(float(STRIDE));
  if(fOff){ gl_Position=vec4(0.,0.,2.,1.); return; }
#ifdef FOLK
  ${'' /* who they are: the card they will still be when they come near enough to be drawn whole (folk/deck.ts) */}
  ivec2 card=ivec2(0); float known=0.; if(fDeck>.5){ int q=int(fDeck-.5); card=cardAt(fVar>.5&&(fKind<.5||(fKind>1.5&&fKind<2.5))?q/${ROWS}:q%${ROWS},min(int(hk(fKm,fS,64u)*${CARDS}.),${CARDS - 1})); known=cardOf(card,0).a; if(known>.1&&fKind<1.5) fH=known; }
#endif
  vec3 wp=PLACED(fP); float d=distance(wp,cameraPosition), px=d*uPx, ph=fH/px, m=max(level(ph),float(STRIDE));
  if(mod(fKm,m)>.5) fOff=true;
#if STRIDE==1
  ${'' /* up close the figure (FIG_V) draws this place instead */}
  if(uNear.x>0.&&distance(wp,uNearEye)<uNear.x-uNear.y*hk(fKm,fS,5u)) fOff=true;
#endif
  if(fOff||d>uFar){ gl_Position=vec4(0.,0.,2.,1.); return; }
  vec3 toC=cameraPosition-wp; vTc=normalize(vec3(toC.x,0.,toC.z)+1e-5); vRt=vec3(vTc.z,0.,-vTc.x);
  float w=fKind>1.5?mix(fKind>2.5?1.3:.55,fVar>.5?1.1:1.75,abs(dot(fD,vRt))):(fKind<.5&&fVar>.5?.36:.5);
  float sm=m>8.?1.45:m>2.?1.2:1., Hd=max(fH*sm,uLv.z*px), Wd=max(w*Hd/fH,px);
  vAl=clamp(m*fH*fH/(Hd*Hd),0.,1.)*clamp(w*Hd/fH/Wd,0.,1.)*smoothstep(uFar,uFar*.8,d)*fFade;
  float h1=hk(fKm,fS,7u), h2=hk(fKm,fS,8u), h3=hk(fKm,fS,9u); vec3 sk=skin(h3);
  ${'' /* as the figure is dressed (FIG_BODY): bare legs below shorts or a dress, a hat or a helmet */}
  bool rd=fKind>1.5, kid=fKind<.5&&fVar>.5; float lw=wearLegs(h2,rd,fKind>.5); vC1=legs(h2,sk);
  if(rd){ vC0=cloth(fract(h1*3.7)); vC2=fVar>.5&&fract(h2*3.3)>=.7?hair(h2,sk):helmet(h2); }
  else { vC0=cloth(picked(h1,kid)); vC2=hatted(h3,kid)?mix(sk,hatCol(h1,h2),.65):mix(sk,hair(fract(h2*5.3)*(kid?.86:1.),sk),.6); }
  if(oneDress(lw,h2)) vC1=vC0; if(lw>.5&&(lw<3.5||lw>4.5)) vC1=mix(vC1,lw>2.5&&lw<3.5?TIGHTS:sk,lw>1.5?.7:.5);
#ifdef FOLK
  if(known>.1){ float f=smoothstep(-.6,.6,dot(fD,vTc)); vC2=mix(cardOf(card,1).rgb,cardOf(card,0).rgb,f); vC0=mix(cardOf(card,3).rgb,cardOf(card,2).rgb,f); vC1=mix(cardOf(card,5).rgb,cardOf(card,4).rgb,f); }
#endif
  vLamp=fLamp; vKind=fKind; vPh=Hd/px; vFront=dot(fD,vTc); vSide=dot(fD,vRt); vVar=fVar; vHalf=.5*Wd*fH/Hd;
  vec3 p=wp+vRt*position.x*Wd*.5+vec3(0.,position.y*Hd,0.);
  vUv=position.xy; vW=p; gl_Position=projectionMatrix*viewMatrix*vec4(p,1.);
}`;
export const MARK_F = /* glsl */ `
uniform float uA2C; varying vec2 vUv; varying vec3 vW, vC0, vC1, vC2, vRt, vTc; varying float vAl, vLamp, vKind, vPh, vFront, vSide, vVar, vHalf;
${'' /* how far q lies from the line a to b, whose x runs along the bicycle and so narrows as it turns to the eye */}
float seg(vec2 q, vec2 a, vec2 b){ a.x*=vSide; b.x*=vSide; vec2 d=b-a, e=q-a; return length(e-d*clamp(dot(e,d)/max(dot(d,d),1e-5),0.,1.)); }
${'' /* a rider's outline, in metres, on the points of the near figure (FIG_V): 1 to 4 the wheels and frame, the legs, the top and the
      head, 0 the street seen between them. No line is thinner than a pixel, so it closes up into the plain card as it shrinks. */}
float riderPart(vec2 q, float px){
  bool sc=vVar>.5, push=vKind>2.5; float s=abs(vSide), thin=max(.022,.6*px);
  vec2 hip=sc?vec2(0.,1.):vec2(-.12,.95), sh=sc?vec2(.06,1.5):vec2(.22,1.38), bar=sc?vec2(.4,1.05):vec2(.46,1.), ft=sc?vec2(.03,.13):vec2(0.,.3), g=q;
  if(push){ hip=vec2(-.06,.9); sh=vec2(-.04,1.43); ft=vec2(-.06,.03); g.x-=.46*vFront; }
  vec2 hd=(g-vec2((sh.x+.07)*vSide,sh.y+.18))/vec2(.12,.15); if(dot(hd,hd)<1.) return 4.;
  if(seg(g,hip,sh)<mix(.17,.12,s)||seg(g,sh,bar)<max(.045,.6*px)) return 3.;
  if(seg(g,hip,ft)<mix(.15,.085,s)) return 2.;
  float R=sc?.11:.34, X=sc?.42:.52, W=R*s+.03;
  for(int i=0;i<2;i++){ vec2 w=vec2(q.x-(i==0?-X:X)*vSide,q.y-R)/vec2(W,R); float l=length(w); if(l<1.&&(l>1.-max(.2,1.4*px/W))) return 1.; }
  if(sc) return seg(q,vec2(-.42,.11),vec2(.34,.11))<max(.03,thin)||seg(q,vec2(.42,.12),vec2(.4,1.05))<thin?1.:0.;
  vec2 Bb=vec2(0.,.28), S=vec2(-.14,.86), H=vec2(.38,.9);
  return min(min(min(seg(q,vec2(-.52,.34),Bb),seg(q,Bb,S)),min(seg(q,Bb,H),seg(q,S,H))),seg(q,vec2(.52,.34),H))<thin?1.:0.;
}
void main(){
  float y=vUv.y, x=abs(vUv.x), al=vAl; bool rider=vKind>1.5;
  ${'' /* a person's outline, once the mark is big enough for one to show: the head round, as large as the figure's (FIG_BODY),
        and narrower than the shoulders */}
#ifdef FOLK
  ${'' /* as much of the street as the modelled people cover, for they are slighter than the boxes were: once too small for a shape, as much fainter */}
  if(!rider){ if(vPh>7.){ if(y>.8?x*x/.2+(y-.91)*(y-.91)/.0075>1.&&(y>.83||x>.62):y>.47?x>mix(.6,.78,smoothstep(.5,.72,y)):x>.5-.12*smoothstep(.3,.0,y)) discard; } else al*=.62; }
#else
  if(vPh>7.&&!rider&&((y>.83&&x*x/.31+(y-.915)*(y-.915)/.0072>1.)||(y<.47&&x>.8))) discard;
#endif
  float tall=vVar>.5?1.85:1.72, part=rider&&vPh>7.?riderPart(vec2(vUv.x*vHalf,y*tall),tall/vPh):-1.;
  if(part==0.) discard;
  float dz=fract(52.9829*fract(dot(gl_FragCoord.xy,vec2(.06711056,.00583715))));
  if(uA2C<.5){ if(al<dz) discard; al=1.; }
  vec3 bike=vec3(.03,.032,.036), alb=part>0.?(part>3.5?vC2:part>2.5?vC0:part>1.5?vC1:bike):y>(rider?.86:.83)?vC2:y>(rider?.42:.47)?vC0:rider?bike:vC1;
  vec3 N=normalize(vRt*vUv.x*.75+vTc*sqrt(max(1.-x*x,0.))+vec3(0.,.3,0.));
#ifdef FOLK
  ${'' /* lit as the modelled people are (folk-gl.ts) */}
  N=normalize(mix(N,normalize(vec3(uSunDir.x*.55,.75,uSunDir.z*.55)),.76));
#endif
  #ifdef FOLK
  vec3 c=lit(alb,N,vW,mix(.82,1.,smoothstep(0.,.3,y))*.94);
#else
  vec3 c=lit(alb,N,vW,mix(.6,1.,y));
#endif
  ${'' /* the street's lamps, as bright as the ground shader lights the link's street; a rider's own lamps, white ahead and red
        behind, seen from wherever the eye is */}
  c+=alb*vec3(1.,.72,.45)*vLamp*uLamps*1.1;
  if(rider&&uLamps>.01&&y>.25&&y<.5) c+=mix(vec3(1.,.05,.02)*1.6,vec3(1.,.95,.85)*2.4,smoothstep(-.3,.3,vFront))*uLamps*smoothstep(4.,1.,vPh)*1.4;
  gl_FragColor=vec4(fog(c,vW,cameraPosition),al);
}`;

/** A figure, drawn for the nearest places only (people.ts chooses them as the trees' NearTrees chooses its trees). FIG_BODY is
 *  the figure without the lattice, which figures-sheet.ts draws standing in rows, with a lattice of its own.
 *
 *  On foot, a stride is `gait`: the heel lands ahead, the foot stands while the body passes over it (going back exactly as fast
 *  as the body goes forward, so that it does not slide on the street), then lifts and swings through, and the knee is wherever
 *  the thigh and the shin meet. The hips sink as both feet touch and rise over the standing leg (a runner's sink as the foot
 *  takes the weight and rise in flight), sway toward that leg, and turn against the shoulders; each arm swings against its leg.
 *  A child's steps are quicker, for the shorter leg, and bounce more.
 *
 *  On a bicycle the feet go round with the cranks, forward over the top, a turn every 4.27 m (two turns of the wheel), and stop level for a few turns in
 *  every ten while the rider coasts; the wheels turn with the street; the bicycle tilts with the hill. Each rider sits
 *  somewhere between a road bicycle's reach and a town bicycle's upright seat, the town bicycle with a frame to step through. */
export const FIG_BODY = /* glsl */ `
attribute vec4 fig;
#ifdef RIDER
attribute vec3 bk0, bk1, bk2;
#endif
varying vec3 vW, vC; varying vec2 vO; varying float vE, vP;
vec3 knee(vec3 h, vec3 f, float l){ vec3 d=f-h; vec2 n=vec2(d.y,-d.x)*sign(d.y+1e-6); return (h+f)*.5+vec3(n*sqrt(max(l*l-dot(d,d)*.25,0.)*(1./(dot(n,n)+1e-9))),0.); }
${'' /* a foot through one stride, from the ground under the hip: u from 0 as the heel lands; g the share of the stride it
      stands for, how far ahead and behind it reaches, how high it lifts (soonest after it leaves the ground, heel first) */}
vec2 gait(float u, vec4 g){
  if(u<g.x) return vec2(g.y*(1.-2.*u/g.x),0.);
  ${'' /* g.w: how far past its landing the foot reaches out ahead late in its swing, as a runner's does, before it comes back
        to land under the body */}
  float v=(u-g.x)/(1.-g.x), e=v*v*(3.-2.*v); return vec2(g.y*(2.*e-1.)+g.w*6.75*v*v*(1.-v),g.z*4.*v*(1.-v)*(1.35-.7*v));
}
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
  int part=int(fig.x+.5); float t=fig.y; vec2 o=fig.zw; vec3 a=vec3(0.), b=vec3(0.,.01,0.), m=vec3(0.); vec2 hw=vec2(0.); float code=0., cut=2.; vO=vec2(t,0.);
  ${'' /* where in the stride a person is comes from the numbers that dress them, to spare a hash at every vertex */}
  float h1=hk(fKm,fS,7u), h2=hk(fKm,fS,8u), h3=hk(fKm,fS,9u), ph=fract(h1*61.7+h2*37.3); vec3 sk=skin(h3), top=cloth(rider?fract(h1*3.7):picked(h1,fKind<.5&&fVar>.5)), bot=legs(h2,sk);
  bool child=!rider&&fKind<.5&&fVar>.5, runner=fKind>.5&&!rider, scoot=rider&&fVar>.5, bend=false, across=false, disc=false; float s=rider?1.:fH/1.72;
  vec3 col=top, q; float lean=0., piv=0., tw=0., shoe=0., ball=0.;
  ${'' /* each person's build, from their own numbers: girth, and what they wear below the waist (wearLegs) */}
  float gir=.86+.4*fract(h3*13.3), lw=wearLegs(h2,rider,runner), sleeve=fract(h1*5.9);
  ${'' /* each program holds its own figure's code only: the walkers' has no bicycle in it */}
#ifndef RIDER
  {
    ${'' /* shoulders and hips each their own width, so some are broad above and some below; legs longer or shorter against the
          body. A child is not a small adult: a head a quarter of the height where an adult's is a sixth, short legs, narrow
          shoulders, round limbs. Heights are in an adult's 1.72 m, and the whole is scaled to the person's own. */}
    float shW=(.16+.04*fract(h1*17.1))*mix(1.,gir,.45), hipW=(.132+.035*fract(h2*23.7))*mix(1.,gir,.7), k=child?.87:.95+.1*fract(h1*41.3), hr=child?.2:.148+.014*fract(h2*3.1);
    if(child){ shW=.15; hipW=.14; gir=1.12; }
    ${'' /* the stride's length a little each person's own, and shorter with the leg; a runner's long, 2.7 m from one foot's
          landing to its next, a little over a quarter of it on the ground and the rest in the air. A child's is as long as the legs allow, a
          little longer than they can plant without stretching, or at an adult's side they would patter like a jogger. A long skirt shortens it. */}
    float Lc=(runner?2.7:1.45)*(.92+.16*h1)*(child?.97:k)*(lw>3.5&&lw<4.5?.85:1.), u0=fract(fX/(Lc*s)+ph), cw=cos(6.2832*u0), sw=sin(6.2832*u0), c2=2.*cw*cw-1.;
    vec4 g=runner?vec4(.27,.135*Lc,.2*k,.22*k):vec4(.52,(child?.25:.26)*Lc,(child?.11:.1)*k,0.);
    ${'' /* c2 is the cosine of twice the stride's angle: the hips' rise and fall, twice a stride (a runner's 0.15 of a stride later) */}
    float bob=k*(runner?-.03*(-.309*c2+1.902*sw*cw):-.035*c2), hy=k*(runner?.87:.895)+bob, sway=(runner?.012:.025)*sw, sy=1.72+bob-2.*hr-.02;
    float ah=.05*mix(1.,gir,.6), thz=min(.07*gir,(hipW-.006)*.5);
    ${'' /* the hips lead: a walker's a little ahead of the feet with the shoulders easy above them, a stroll; a runner's further,
          and the body above them tipped well forward, so that the feet land under the body and trail out behind. The lean
          turns about the hips, and the legs keep their length. */}
    float hx=runner?.07:.05; lean=runner?.3:-.03; piv=hy;
    if(part==0){ a=vec3(hx,hy-.03,sway); b=vec3(hx,sy,sway); hw=vec2(.1*gir,mix(hipW,shW,t)); tw=cw*mix(.02,-.03,t); }
    else if(part==1){
      ${'' /* a hat with a brim on one adult in five and every second child, as the sun asks */}
      bool hat=hatted(h3,child); a=vec3(hx+.02,sy+.02+hr,sway*.6); ball=hr*(hat?1.7:1.); vO=o*(hat?1.7:1.); code=hat?(capped(h2)?10.:7.):5.; col=hat?hatCol(h1,h2):hair(fract(h2*5.3)*(child?.86:1.),sk); disc=true;
    }
    else if(part<4){
      float sd=part==2?1.:-1.; vec2 f=gait(fract(u0+(sd>0.?0.:.5)),g);
      a=vec3(hx+.02*cw*sd,hy,(thz+.004)*sd+sway); b=vec3(f.x,f.y+.03,.075*sd); m=knee(a,b,(runner?.49:.47)*k); bend=true; shoe=.035;
      hw=t<.25?vec2(.08*gir,thz):t<.75?vec2(.06*mix(1.,gir,.6)):vec2(.08,.055);
      ${'' /* shorts to above the knee, with the leg bare below; trousers down to the shoe; under a skirt the thigh is the skirt's colour,
            so that it does not show where the stride carries it through, and the leg below is bare or in tights */}
      col=oneDress(lw,h2)?top:bot; cut=lw>3.5&&lw<4.5?.7:lw>1.5?.22:lw>.5?.26+.14*fract(h2*31.):2.; if(lw>1.5){ hw*=.75; a.z*=.6; m.z*=.6; b.z*=.8; } if(lw>2.5&&lw<3.5){ col=TIGHTS; cut=2.; } code=fract(h2*77.)<WHITE_SHOES?8.:9.;
    }
    else if(part==6){
      ${'' /* a skirt: from the waist to mid thigh, or to the shin and wide enough there for the stride. On anyone else it is
            folded to nothing inside the body. */}
      if(lw>1.5){ bool lng=lw>3.5&&lw<4.5; a=vec3(hx,hy+.07,sway); b=vec3(hx-.01,(lng?.25:.67)*k+bob,sway*.5); hw=mix(vec2(.105*gir,hipW),lng?vec2(.3,.23):vec2(.165,.185)*mix(1.,gir,.5),t); col=oneDress(lw,h2)?top:bot; }
      else a=b=vec3(hx,hy,sway);
    }
    else {
      float sd=part==4?1.:-1.; a=vec3(hx-.03*cw*sd,sy-.04,(shW+ah+.004)*sd+sway);
      ${'' /* a runner's forearm is bent up at the elbow, 1.5 radians on from the upper arm; the arm is drawn shoulder to fist. A
            walker's hangs clear of the hip. */}
      float th=runner?-.55*cw*sd-.3:-(child?.36:.3)*(.7+.6*h3)*cw*sd+.08, sn=sin(th), cs=cos(th), al=child?.5:.6;
      b=runner?a+.29*vec3(sn,-cs,0.)+.27*vec3(.0707*sn+.9975*cs,.9975*sn-.0707*cs,-.1*sd):a+vec3(al*sn,-al*cs,max(.036,hipW-shW+.045)*sd);
      ${'' /* short sleeves, a singlet or long sleeves, in the city's shares */}
      hw=vec2(ah*mix(1.,.84,t)); cut=sleeve<SLEEVE.x?.3:sleeve<SLEEVE.y?.06:.9;
    }
  }
#else
  {
    ${'' /* a rider pushing (bit 7) walks on the bicycle's left, upright, a hand on its near grip, the other arm swinging */}
    ${'' /* the cranks turn once in 4.27 m, the wheels twice, and one pushing takes three steps (a stride and a half), so one
          sine and cosine give all three. Of every ten turns, six to nine are pedalled and the rest coasted with the cranks
          level (some riders never coast). */}
    bool push=fKind>2.5; float up=scoot?0.:fract(h2*7.3), hl=fract(h1*11.9), rev=fX/4.27+10.*ph, c0=cos(6.2832*fract(rev)), s0=sin(6.2832*fract(rev));
    float u0=fract(3.*rev), cw=4.*c0*c0*c0-3.*c0, turn=fract(rev*.1)*10.; bool coast=push||turn>=(h1>.8?10.:6.+floor(h1*5.));
    vec3 hip=scoot?vec3(0.,1.,0.):vec3(-.12,.95,0.), sh=scoot?vec3(.06,1.5,0.):mix(vec3(.24,1.36,0.),vec3(.13,1.44,0.),up), bar=scoot?vec3(.4,1.05,0.):mix(vec3(.47,.98,0.),vec3(.4,1.08,0.),up);
    vec3 Bb=vec3(${CRANK.map(F3).join(',')}), dir=coast?vec3(1.,0.,0.):vec3(c0,-s0,0.);
    if(push){ hip=vec3(-.06,.88-.035*(2.*cw*cw-1.),.46); sh=hip+vec3(.02,.5,0.); }
    gir=mix(1.,gir,.7); float shW=(.16+.03*fract(h1*17.1))*mix(1.,gir,.5), ah=.05*mix(1.,gir,.6), dep=.105*gir; vec3 d=(sh-hip)*1.85;
    ${'' /* the torso starts above the saddle, the arms outside the shoulders, the legs outside the frame and the saddle's nose */}
    if(part==0){ a=hip+d*.05; b=sh; hw=vec2(dep,mix(.145,shW,t)); }
    else if(part==1){
      ${'' /* a helmet, as the law asks, on all who pedal and most who scoot */}
      bool lid=!scoot||fract(h2*3.3)<.7; a=sh+vec3(.07,.05+.148,sh.z*0.); ball=.148; vO=o; code=lid?6.:5.; col=lid?helmet(h2):hair(h2,sk); disc=true;
    }
    else if(part<4){
      float sd=part==2?1.:-1.; vec3 z=vec3(0.,0.,.115*sd);
      vec3 ft=scoot?vec3(sd>0.?-.08:.14,.15,0.):Bb+vec3(0.,.02,0.)+.17*dir*sd;
      if(push){ vec2 f=gait(fract(u0+(sd>0.?0.:.5)),vec4(.52,.37,.1,0.)); ft=vec3(hip.x+f.x,f.y+.03,hip.z); shoe=.035; z*=.7; }
      a=hip+z*1.05; b=ft+z; m=knee(hip,ft,push?.4625:.47)+z; bend=true; hw=t<.25?vec2(.08*gir,.072):t<.75?vec2(.06):vec2(.07,.055);
      col=bot; cut=lw>.5?.3+.12*fract(h2*31.):2.; code=fract(h2*77.)<WHITE_SHOES?8.:9.;
    }
    else if(part<6){ float sd=part==4?1.:-1.; a=sh+vec3(0.,-.03,(shW+ah+.004)*sd); b=bar+vec3(0.,.025,.2*sd); hw=vec2(ah*mix(1.,.84,t)); cut=sleeve<SLEEVE_R.x?.3:sleeve<SLEEVE_R.y?.06:.9;
      if(push){ b=sd>0.?a+.6*vec3(-.3*cw,-.95,.08):bar+vec3(-.04,.025,.2); } }
    else {
      ${'' /* the bicycle or scooter and what rides with it, which figures.ts has already stood in place for a rider leaning to
            the bars (bk0), one upright (bk1) and a scooter (bk2): all that is left is what turns or is this rider's own */}
      disc=true; q=scoot?bk2:mix(bk0,bk1,up); col=vec3(.02);
      ${'' /* one colour looked up, for the frame or for the backpack */}
      vec3 cl=cloth(part==15?fract(hl*31.):fract(h3*7.1));
      if(part<12){
        ${'' /* the top tube dropped on a town bicycle to step through: bk2 holds it, where a scooter has none */}
        if(part==9) q=scoot?vec3(${AWAY.map(F3).join(',')}):up>.6?bk2+(bk1-bk0)*(up-${F3(STEP)}):q;
        col=mix(vec3(.025),cl,.5);
      }
      else if(part==13) col=vec3(.03);
      else if(part==14){ vec2 r=q.xy-Bb.xy; q.xy=Bb.xy+r.x*dir.xy+r.y*vec2(-dir.y,dir.x); col=vec3(.12); }
      else if(part==15){
        ${'' /* what is carried: a backpack on three riders in ten, clear of the back however broad; one pushing wears it as
              one standing on a scooter does. Not carried, it is folded away inside the body. */}
        if(push) q=bk2+hip-vec3(0.,1.,0.);
        q.xy+=vec2(-d.y,d.x)*(.105*(gir-1.)); if(hl>=.3) q=hip+d*.3; col=mix(vec3(.03),cl,.6);
      }
      else if(part==16){
        ${'' /* or a basket before the handlebar of a town bicycle, clear of the lamp below it */}
        if(hl<.3||hl>=.55||up<=.45||push) q=bar; col=hl<.45?vec3(.3,.21,.11):vec3(.06);
      }
      else if(part>16&&part<19){ float c=2.*c0*c0-1., sn=2.*s0*c0; vO=vec2(c*o.x-sn*o.y,sn*o.x+c*o.y); code=scoot?4.:3.; }
      else if(part>18){
        ${'' /* the front lamp on the fork's crown, above the tyre and under any basket; the rear one behind the seat post */}
        bool fr=part==19; a=q; ball=.04; vO=o; code=fr?1.:2.; col=fr?vec3(.9):vec3(.5,.03,.02); }
    }
  }
#endif
  if(!disc){
    vec3 c=mix(a,b,t), ax=b-a; if(bend){ c=t<.25?a:t<.75?m:b; ax=t<.25?m-a:t<.75?b-a:b-m; if(t>.75) c.x+=shoe; }
    if(across) q=c+vec3(o.y*hw.x,o.x*hw.y,0.);
    else { vec2 n=vec2(ax.y,-ax.x)*inversesqrt(dot(ax.xy,ax.xy)+1e-9); q=c+vec3(n*(o.x*hw.x),o.y*hw.y); q.x+=tw*o.y; }
  }
  if(ball>0.) q=a;
  q.x+=max(q.y-piv,0.)*lean; q*=s; if(rider) q.y+=q.x*fSl;
  vec3 p=wp+fD*q.x+vec3(0.,q.y,0.)+fL*q.z;
  ${'' /* a head is a square that faces the eye, which the fragment shader rounds into a ball; a lamp one it rounds into a dot */}
  if(ball>0.) p+=(vec3(viewMatrix[0][0],viewMatrix[1][0],viewMatrix[2][0])*o.x+vec3(viewMatrix[0][1],viewMatrix[1][1],viewMatrix[2][1])*o.y)*(ball*s);
  ${'' /* What the fragment shader is handed is kept to ten numbers, as few as before the figures had faces and sleeves: each
        one more costs every vertex of every figure, far more than the arithmetic here. So what is the same all over a part
        rides in the fraction of its code: how far along a limb its cloth reaches, or for a head the way the person faces
        (ahead's x, and the sign of its z in the upper half). And what is the same all over a person is packed in one number:
        skin and the street's light in 64 steps each, and the fade at a link's end in the fraction. The margins keep a
        rounding in between from tipping a whole number over. */}
  float pf=part==1?clamp(fD.x*.5+.5,0.,1.)*.44+(fD.z<0.?.5:0.):min(cut,1.05)*.85;
  vE=code+.02+pf; vP=floor(h3*63.+.5)*64.+floor(clamp(fLamp,0.,1.)*63.+.5)+.005+clamp(fFade,0.,1.)*.98;
  vC=col; vW=p; gl_Position=projectionMatrix*viewMatrix*vec4(p,1.);
}`;
export const FIG_V = LATTICE + FIG_BODY;
export const FIG_F = /* glsl */ `
uniform float uA2C; varying vec3 vW, vC; varying vec2 vO; varying float vE, vP;
${'' /* how far along Z from P the nearest point to the eye is on a cone about the upright, its radius r0 at height y0 and r1 at y1; -8 if none */}
float cone(vec3 P, vec3 Z, float y0, float y1, float r0, float r1){
  float k=(r1-r0)/(y1-y0), R=r0+k*(P.y-y0), A=1.-Z.y*Z.y*(1.+k*k), B=dot(P.xz,Z.xz)-k*Z.y*R, D=B*B-A*(dot(P.xz,P.xz)-R*R); if(D<0.) return -8.;
  A=abs(A)<1e-4?1e-4:A; vec2 t=(-B+vec2(1.,-1.)*sqrt(D))/A, y=P.y+Z.y*t; if(t.x<t.y){ t=t.yx; y=y.yx; } return y.x>=y0&&y.x<=y1?t.x:y.y>=y0&&y.y<=y1?t.y:-8.; }
void main(){
  ${'' /* unpacked as FIG_BODY packed them: the part's code and what rides in its fraction; the person's fade, light and skin */}
  float kd=floor(vE), pf=vE-kd-.02, pk=floor(vP), fade=(vP-pk-.005)*(1./.98), lamp=mod(pk,64.)*(1./63.), cut=pf*(1./.85);
  float dz=fract(52.9829*fract(dot(gl_FragCoord.xy,vec2(.06711056,.00583715)))); if(fade<dz) discard;
  vec3 N, alb=vC, sk=mix(vec3(.09,.05,.035),vec3(.52,.36,.28),floor(pk*(1./64.))*(1./63.));
  if((kd>4.5&&kd<7.5)||kd>9.5){
    ${'' /* a head: a ball cut from its square and lit as one. The face looks the way the person goes, with hair above and
          behind it, or a helmet down to the brow, or a sun hat. */}
    float r2=dot(vO,vO), hx=(pf>.49?pf-.5:pf)*(2./.44)-1., hz=sqrt(max(1.-hx*hx,0.))*(pf>.49?-1.:1.); vec3 X=vec3(viewMatrix[0][0],viewMatrix[1][0],viewMatrix[2][0]), Y=vec3(viewMatrix[0][1],viewMatrix[1][1],viewMatrix[2][1]), Z=vec3(viewMatrix[0][2],viewMatrix[1][2],viewMatrix[2][2]);
    bool hat=false;
    if(kd>9.5){
      ${'' /* a cap: a shell close over the head down to the brow, and a peak ahead of it, a flat ellipsoid */}
      vec3 P=X*vO.x+Y*vO.y, F=vec3(hx,0.,hz), G=vec3(hz,0.,-hx), I=1./vec3(.74,.1,.7); float d=r2<1.?sqrt(1.-r2):-8., c=r2<1.19?sqrt(1.19-r2):-8.; if(P.y+Z.y*c<.24) c=-8.;
      vec3 p=vec3(dot(P,F)-.95,P.y-.26,dot(P,G))*I, z=vec3(dot(Z,F),Z.y,dot(Z,G))*I; float A=dot(z,z), B=dot(p,z), D=B*B-A*(dot(p,p)-1.), b=D>0.?(sqrt(D)-B)/A:-8., e=max(b,c);
      if(e>d){ hat=true; if(b>c){ vec3 n=(p+z*b)*I; N=normalize(F*n.x+vec3(0.,n.y,0.)+G*n.z); alb=vC*.8; } else { N=normalize(P+Z*c); alb=vC; } }
    }
    else if(kd>6.5){
      ${'' /* a hat is a crown, a little narrower at its top, with a band about its foot, and a brim that slopes down from there:
            each found where the line from the eye meets it, in the head's own radius, and the nearest of them and the head shown */}
      vec3 P=X*vO.x+Y*vO.y; float d=r2<1.?sqrt(1.-r2):-8., c=cone(P,Z,.24,1.08,1.05,.82), b=cone(P,Z,.06,.27,1.52,1.02), u=Z.y>.02?(1.08-P.y)/Z.y:-8.; vec2 uv=P.xz+Z.xz*u; if(dot(uv,uv)>.6724) u=-8.;
      float e=max(max(c,b),u); if(e>d){ hat=true; vec3 h=P+Z*e; vec2 rd=normalize(h.xz+1e-5); N=u>=e?vec3(0.,1.,0.):b>=e?normalize(vec3(rd.x*.42,1.,rd.y*.42)):normalize(vec3(rd.x,.27,rd.y));
        alb=vC*(b>=e?(dot(N,Z)<0.?.4:.92):u<e&&h.y<.44?.35:1.); if(dot(N,Z)<0.) N=-N; }
    }
    if(r2>1.&&!hat) discard;
    if(hat){}
    else {
      N=normalize(X*vO.x+Y*vO.y+Z*sqrt(1.-r2)); float f=N.x*hx+N.z*hz, sd=N.x*hz-N.z*hx; bool face=f>.12&&N.y<.38+.2*f;
      alb=kd>6.5?(face?sk*.8:sk*.22):kd>5.5?(N.y>.12?vC:face?sk:sk*.22):(face?sk:vC);
      if(f>.3&&length(vec2(abs(sd)-.36,N.y-.02))<.085) alb=vec3(.015);
    }
  } else {
    ${'' /* a wheel, cut round from its square: a scooter's whole, a bicycle's the tyre, the hub, and eight spokes that turn
          with it, thin enough to be half there */}
    if(kd>.5&&kd<2.5&&dot(vO,vO)>1.) discard;
    if(kd>2.5&&kd<4.5){ float r=length(vO); vec2 e=abs(vO); if(r>1.||(kd<3.5&&r<.84&&r>.13&&(min(min(e.x,e.y),abs(e.x-e.y)*.707)>.03||dz>.55))) discard; }
    N=normalize(cross(dFdx(vW),dFdy(vW))); if(dot(N,cameraPosition-vW)<0.) N=-N;
    ${'' /* cloth as far along a limb as it reaches, then skin; a shoe at the end of a leg, white or black */}
    if(vO.x>cut) alb=sk; if(kd>7.5&&vO.x>.9) alb=kd>8.5?vec3(.03):vec3(.6);
  }
  vec3 c=lit(alb,N,vW,1.)+alb*vec3(1.,.72,.45)*lamp*uLamps*1.1;
  if(kd>.5&&kd<2.5) c+=(kd<1.5?vec3(1.,.95,.85)*3.:vec3(1.,.05,.02)*2.)*uLamps;
  gl_FragColor=vec4(fog(c,vW,cameraPosition),1.);
}`;

/** The height in pixels below which a person casts no shadow, and from which a cell of a tile draws its shadows (people.ts):
 *  a shadow under a person two or three pixels tall does not show, and costs as much as one that does. Shadows fade in over the
 *  next two pixels. */
export const SHADOW_PX = 4;
/** A shadow on the ground from each person standing up close, a quad drawn by multiplying what is under it: thin across the sun
 *  for one on foot, a bicycle's length along their way for a rider, long when the sun is low. None where the ground is already
 *  in a building's or a cloud's shade, none for a mark that stands for several. */
export const SHADOW_V = /* glsl */ `${LATTICE}
varying vec3 vW; varying float vK, vY;
void main(){
  lattice(float(STRIDE));
  if(fOff){ gl_Position=vec4(0.,0.,2.,1.); return; }
  vec3 wp=PLACED(fP); float d=distance(wp,cameraPosition), px=d*uPx, ph=fH/px;
  if(level(ph)>1.||float(STRIDE)>1.) fOff=true;
  if(fOff||uSunDir.y<.03||ph<${SHADOW_PX.toFixed(1)}){ gl_Position=vec4(0.,0.,2.,1.); return; }
  vec2 s=-uSunDir.xz/max(uSunDir.y,.05)*fH; float sl=length(s); if(sl>30.) s*=30./sl;
  vec3 b=fKind>1.5?fD*(fVar>.5?.45:.85):normalize(vec3(-s.y,0.,s.x)+1e-5)*.2;
  vec3 p=wp+b*position.x*(1.-.45*position.y)+vec3(s.x,0.,s.y)*position.y; p.y+=.06;
  vK=.55*fFade*smoothstep(${SHADOW_PX.toFixed(1)},${(SHADOW_PX + 2).toFixed(1)},ph)*smoothstep(.03,.12,uSunDir.y)*(1.-smoothstep(uFocusDist*1.2,uFocusDist*3.,d)); vY=position.y;
  vW=p; gl_Position=projectionMatrix*viewMatrix*vec4(p,1.);
}`;
export const SHADOW_F = /* glsl */ `
varying vec3 vW; varying float vK, vY;
void main(){ float k=vK*(1.-.5*vY)*shadowAt(vW,vec3(0.,1.,0.))*cloudShadow(vW); gl_FragColor=vec4(vec3(1.-k),1.); }`;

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
