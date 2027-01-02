/** The shaders that move, shape and paint the people of people.ts.
 *
 *  Three rules let one figure be drawn with 1,800 triangles or with 50 and nothing jump between:
 *  - a vertex on its way to the next level's place is moved in the rest pose first (`mix(a, b, w)`), and only then posed;
 *  - the pose is a function of where a point rests and which limb it is on, with no weights stored, so every point between two
 *    vertices bends as the limb does;
 *  - collars, cuffs, stripes and faces are painted by where a point rests, not by the mesh, so they stay as the mesh melts. */

export const lin = (c: number) => { const v = c / 255; return v <= 0.04045 ? v / 12.92 : ((v + 0.055) / 1.055) ** 2.4; };
const rgb = (h: string) => `vec3(${[1, 3, 5].map((i) => lin(parseInt(h.slice(i, i + 2), 16)).toFixed(4)).join(',')})`;
/** Outfits put together by eye, not by chance: what is worn above, below, the accent (a hat, a print, a stripe), the shoes. */
export const OUTFITS = [
  ['#6b747b', '#1c1c2e', '#c4675c', '#c4675c'], ['#2c55bd', '#eadfc6', '#efc95a', '#5a3623'], ['#93aa84', '#43302a', '#eda49d', '#ece4d2'], ['#26262c', '#86a6c9', '#cddb3f', '#26262c'],
  ['#c65c34', '#232d4b', '#a6cbe4', '#f1eee6'], ['#b49ad6', '#28493a', '#efe2c0', '#6e2231'], ['#f0c94f', '#3f659b', '#d4492c', '#f1eee6'], ['#f1eee6', '#64663a', '#c65c34', '#26262c'],
  ['#6e2231', '#a3a29d', '#eda49d', '#26262c'], ['#9cc4de', '#a8713f', '#232d4b', '#5a3623'], ['#28493a', '#e9dfc9', '#e8853a', '#b88a55'], ['#e98f92', '#2a2a30', '#b5281f', '#f1eee6']];
/** for a city that dresses dark (Melbourne): the same care, mostly in black, charcoal and ink, with one thing that sings */
export const OUTFITS_DARK = [
  ['#232328', '#2e2f36', '#d4492c', '#1d1d21'], ['#3a3b42', '#232328', '#cddb3f', '#f1eee6'], ['#1f2a44', '#232328', '#e9dfc9', '#5a3623'], ['#232328', '#55565c', '#2c55bd', '#232328'],
  ['#6e2231', '#26262c', '#eda49d', '#26262c'], ['#28493a', '#232328', '#e9dfc9', '#43302a'], ['#d9d0bb', '#232328', '#6e2231', '#232328'], ['#43302a', '#2b2b31', '#e8853a', '#232328'],
  ['#55565c', '#1f2a44', '#f0c94f', '#f1eee6'], ['#232328', '#64663a', '#b49ad6', '#232328'], ['#2c3550', '#a3a29d', '#c65c34', '#232328'], ['#232328', '#232328', '#b5281f', '#b5281f']];
const table = (o: string[][]) => `const vec3 WEAR_C[${o.length * 4}]=vec3[${o.length * 4}](${o.flat().map(rgb).join(',')});`;
/** Skin, by its individual typology angle (ITA, degrees: how dermatology scores lightness; over 41 is light, 28 to 41 intermediate,
 *  10 to 28 tan, -30 to 10 brown, below that dark). `SKIN_SEEN` is how each should look on the screen; `SKIN` is what has to be
 *  painted for the light of the prototype's page to show it so (tools/people/skin.mjs), for that light lifts and greys a colour. */
export const SKIN_SEEN: [number, string][] = [[-50, '#593929'], [-35, '#764d37'], [-18, '#8c5d40'], [-4, '#986948'], [10, '#a27653'], [22, '#ad825f'], [33, '#b78f6f'], [45, '#c8a183']];
const SKIN: [number, string][] = [[-50, '#4f3a2f'], [-35, '#63483a'], [-18, '#725341'], [-4, '#7c5b47'], [10, '#84644e'], [22, '#8f6d57'], [33, '#9a7662'], [45, '#b2856f']];
/** the same for a city's light, whose midday sun is three times the page's (tools/people/skin-city.mjs), and how much a face in shade is
 *  lifted there, for the city's tone curve would otherwise take a brown face much
 *  further down than the pavement it is on, and the blue of the sky turn it grey */
const SKIN_CITY: [number, string][] = [[-50, '#3d2f29'], [-35, '#4d3b34'], [-18, '#5d463a'], [-4, '#685042'], [10, '#715948'], [22, '#7c6251'], [33, '#8a6f5f'], [45, '#a48371']], SHADE = [2.6, 2.25, 1.9];
/** the paint for the third of a person's numbers in a city, as the shader's `tone` mixes it */
export function toneAt(h: number): [number, number, number] { const a = h * 95 - 50, c = SKIN_CITY.map(([, x]) => [1, 3, 5].map((i) => lin(parseInt(x.slice(i, i + 2), 16)))); let i = 1; while (i < SKIN_CITY.length - 1 && a > SKIN_CITY[i][0]) i++; const t = Math.min(1, Math.max(0, (a - SKIN_CITY[i - 1][0]) / (SKIN_CITY[i][0] - SKIN_CITY[i - 1][0]))); return [0, 1, 2].map((j) => c[i - 1][j] + (c[i][j] - c[i - 1][j]) * t) as [number, number, number]; }
/** mix.ts's hair, in order */
export const HAIR_C = [[0.014, 0.012, 0.012], [0.032, 0.022, 0.017], [0.065, 0.04, 0.026], [0.14, 0.085, 0.048], [0.36, 0.25, 0.12], [0.25, 0.075, 0.025], [0.17, 0.17, 0.175], [0.56, 0.55, 0.53]];
/** the third of a person's numbers, from 0 to 1, for an angle */
export const skinAt = (ita: number) => Math.min(1, Math.max(0, (ita + 50) / 95));

/** who: three numbers that dress a person (the third is where on the ramp their skin falls), and what they are doing (POSE) with
 *  sixteen times their face (mix.ts `pack`); at: where they stand and the way they face */
/** how somebody bears their weight: walking, running, or standing one of ten ways. Most are on one leg more than the other, as people are. */
export const POSE = { walk: 0, hip: 1, phone: 2, pockets: 3, run: 4, crossed: 5, folded: 6, behind: 7, wide: 8, slouch: 9, texting: 10, strap: 11, /** in a wheelchair */ sit: 12, /** walking hand in hand: an adult by the left, a child by the right */ hand: 13, /** walking behind a pram or a frame */ push: 14, /** on a road bicycle, a town one, a scooter; walking on the left of a bicycle */ road: 15, town: 16, scoot: 17, lead: 18, /** sitting on a bench, or at a table; on a seat 0.46 m up */ bench: 19, table: 20 } as const;
/** poses a person's number has room for, below their face */
export const POSES_MAX = 32;

/** Each person's pose, worked out once a frame into a texture four pictures deep: a row of six cells a person (`CELLS`), their trunk, head,
 *  two legs and two arms. The mesh then only looks up the limb a vertex is on. The same few dozen lines would otherwise be gone through
 *  for every one of a person's vertices, a hundred of them even far away, and that was half of what people cost to draw. */
export const CELLS = 6, POSES = 4;
/** what the pose needs to know of somebody's body, in one number: child, old (1, or 2 with a stick), runner, aid (0 to 4), a bag or a pack, a man */
export const bodyOf = (k: { child?: boolean; old?: boolean; stick?: boolean; runner?: boolean; aid?: string; bag?: string; man?: boolean }) => +!!k.child + 2 * (k.stick ? 2 : +!!k.old) + 6 * (+!!k.runner + 2 * ((k.aid ? { frame: 1, chair: 2, power: 3, pram: 4 }[k.aid as 'frame'] : 0) + 5 * ((k.bag === 'pack' ? 2 : +!!k.bag) + 3 * +!!k.man)));
const SHAPE = /* glsl */ `
const float PI2=6.2831853, HIP=.88, KNEE=.475, ANK=.085, SHO=1.265, ELB=1.04, WRI=.83;
vec3 yaw(vec3 p, float r){ float c=cos(r), s=sin(r); return vec3(p.x*c+p.z*s,p.y,p.z*c-p.x*s); }
vec3 roll(vec3 p, float r){ float c=cos(r), s=sin(r); return vec3(p.x,p.y*c+p.z*s,p.z*c-p.y*s); } ${'' /* + lifts the left */}
vec3 tip(vec3 p, float r){ float c=cos(r), s=sin(r); return vec3(p.x*c-p.y*s,p.x*s+p.y*c,p.z); } ${'' /* + lifts what is ahead */}
${'' /* the smallest turn that takes straight down to u */}
vec3 hang(vec3 l, vec3 u){ vec3 v=cross(vec3(0.,-1.,0.),u); return l*-u.y+cross(v,l)+v*(dot(v,l)/max(1.-u.y,1e-3)); }
struct Hold { vec3 move; float yawP, yawS, rollP, rollS, lean, nod, look, cock; } P;
${'' /* which way the left crank points after so many metres: round once in 4.27 m, over the top and down ahead, and of every ten turns six to
      nine pedalled and the rest coasted with the cranks level (some riders never coast) */}
vec2 crank(float metres, float S, vec3 who){ float rev=metres/(4.27*S)+10.*fract(who.x*61.7+who.y*37.3), a=6.2832*fract(rev); return fract(rev*.1)*10.>=(who.x>.8?10.:6.+floor(who.x*5.))?vec2(1.,0.):vec2(cos(a),-sin(a)); }
float K, KA, uOld; ${'' /* a child's legs and arms against an adult's; whether they are old */}
${'' /* the trunk: the pelvis turns and tilts one way, the shoulders the other, the spine between them */}
vec3 trunk(vec3 p){ float h=HIP*K, t=smoothstep(h+.03,h+.38,p.y); p.y-=h; p=roll(p,mix(P.rollP,P.rollS,t)); p=yaw(p,mix(P.yawP,P.yawS,t)); p=tip(p,-P.lean*smoothstep(-.1,.3,p.y)); p.y+=h; if(uOld>.5) p.x+=.04*smoothstep(1.02,1.36,p.y); return p+P.move; } ${'' /* and an old back is rounded */}
`;
/** people a row in the table of them (poses.ts), four texels each, and in the textures of poses, six cells each */
export const ACROSS = 256;
/** one cell of six for each instance of a quad */
export const POSE_V = /* glsl */ `
precision highp float; precision highp int; uniform highp sampler2D uFolk;
in vec3 position; uniform vec2 uSize; flat out vec4 vWho; flat out vec3 vGo; out float vCell;
void main(){ ivec2 i=ivec2(gl_InstanceID%${ACROSS},gl_InstanceID/${ACROSS}), q=ivec2(i.x*4,i.y); vWho=texelFetch(uFolk,q+ivec2(1,0),0); vGo=vec3(texelFetch(uFolk,q+ivec2(2,0),0).zw,texelFetch(uFolk,q+ivec2(3,0),0).x);
  vCell=position.x*6.; gl_Position=vec4((vec2(i.x*6,i.y)+position.xy*vec2(6.,1.))/uSize*2.-1.,0.,1.); }`;
/** The pose, worked out: `stance` for somebody, then `cellOf` for the parts wanted. */
const POSE_GLSL = /* glsl */ `
float bKid, bRun, bAid, bBag; vec2 bTall, go; vec4 who;
${'' /* where the middle joint of a limb of two bones is, bent toward pole */}
vec3 joint(vec3 h, inout vec3 t, float l1, float l2, vec3 pole){
  vec3 d=t-h; float D=length(d), m=(l1+l2)*.998; if(D>m){ t=h+d*(m/D); D=m; d=t-h; } vec3 u=d/D; float x=(D*D+l1*l1-l2*l2)/(2.*D);
  return h+u*x+normalize(pole-u*dot(pole,u))*sqrt(max(l1*l1-x*x,0.)); }
vec4 SUP, FRE; ${'' /* the foot that carries and the one that is free: how far ahead, how far out, how turned out, how far its heel is off the ground (radians) */}
${'' /* a foot through its stride: where its ankle is and how it tilts. It lands on the heel, rolls flat, leaves by the toe. */}
vec3 foot(float u, float st, float g, float lift, float strike, float push){
  float x, r, y=0.;
  if(u<st){ float s=u/st; x=g*(1.-2.*s); r=strike*(1.-smoothstep(0.,.16,s))-push*smoothstep(.58,1.,s); }
  else { float v=(u-st)/(1.-st), e=v*v*(3.-2.*v); x=g*(2.*e-1.)+.06*sin(3.1416*v)*v; r=mix(-push,strike,smoothstep(0.,.8,v)); y=lift*sin(3.1416*pow(v,.75)); }
  vec2 pv=r>0.?vec2(-.07,0.):vec2(.11,0.), o=vec2(0.,ANK)-pv; float c=cos(r), s=sin(r);
  return vec3(x+pv.x+o.x*c-o.y*s,y+o.x*s+o.y*c,r); }
int pose; bool kid, run, sit, held, push, walk, ride, scoot, lead, seat, tel; vec2 CR; ${'' /* CR: which way the left crank points */} float S, u0, c1, s1, life, st, g, spread, up;
${'' /* a leg, s its side: the hip, the knee, the ankle, how the foot tilts and how it is turned out */}
void leg(float s, out vec3 H, out vec3 k, out vec3 T, out float r, out float yw){
  float L1=(HIP-KNEE)*K, L2=(KNEE-ANK)*K; H=trunk(vec3(0.,HIP*K,.079*s)); r=0.; yw=.1*s;
      if(walk){ vec3 f=foot(fract(u0+(s>0.?0.:.5)),st,g*(kid?1.:1.),run?.2:uOld>.5?.028:.045,run?.1:uOld>.5?.2:.34,run?.95:uOld>.5?.5:.8); T=vec3(f.x,f.y*1.,spread*s); r=f.z; if(kid) T.y=ANK+(f.y-ANK)*.9; }
      else { float free=clamp(.5-.5*s1*s,0.,1.); vec4 F=mix(SUP,FRE,free); float ch_=cos(F.w), sh_=sin(F.w); T=vec3(F.x+.11*(1.-ch_)+ANK*sh_,ANK*ch_+.11*sh_+.02*(1.-s1*s1),F.y*s); r=-F.w; yw=F.z*s; if(kid) T.y=ANK+(T.y-ANK)*.9; }
      if(sit){ T=vec3(.43,.165,.085*s); r=0.; yw=.08*s; }
  if(ride){ vec2 pd=vec2(0.,.28)+.17*CR*s; r=-.12-.16*CR.y*s; T=vec3(pd.x-.1,pd.y+.115,.115*s); yw=.04*s; }
  if(scoot){ T=vec3(s>0.?-.16:.13,.135+ANK,.035*s); yw=s>0.?.5:.12; }
  if(seat){ ${'' /* feet flat, one leg over the other, or both stretched out; a child's hang */}
    float way=fract(who.x*53.1), over=who.y>.5?1.:-1.; T=vec3(.4/S,ANK,.1*s); if(kid){ T=vec3(.3/S,.25/S,.07*s); r=-.25; } else if(way<.3&&s==over){ T=vec3(.5,.36/S,-.03*s); r=-.35; yw=-.1*s; } else if(way<.3) T.z=.05*s; else if(way<.45){ T=vec3(.62,ANK+.01,.06*s); r=.3; } else if(way<.6&&s==over) T.x-=.2; }
  k=joint(H,T,L1,L2,yaw(sit||seat?vec3(1.,.8,0.):ride?vec3(1.,.5,0.):vec3(1.,0.,0.),-yw));
}
${'' /* an arm, sd its side: the shoulder, the elbow, the wrist, which way the hand hangs, and a stick's foot */}
void arm(float sd, out vec3 H, out vec3 e, out vec3 T, out vec3 u3, out vec3 tipS){
    vec3 S0=vec3(0.,SHO+up,.15*sd); H=trunk(S0); float L1=(SHO-ELB)*KA, L2=(ELB-WRI)*KA, ph=PI2*(u0-.05), sw=-sd*cos(ph), th, el; vec3 pl=vec3(-1.,0.,.25*sd);
    bool cane=uOld>1.5&&sd<0., act=sd>0.?who.y>.5:who.y<=.5; ${'' /* the busy hand */}
    ${'' /* what each hand is at: 0 hanging or swinging, 1 on the hip, 2 holding a telephone, 3 in a pocket, 4 folded, 5 behind, 7 on the strap of a bag */}
    float odd=fract(who.x*31.7+who.y*3.1); int hand=0;
    if(pose==0){ if(act) hand=odd<.1?2:odd<.24?3:odd<.6&&bBag>.5&&bBag<1.5?7:0; } else if(pose==1) hand=act?1:0; else if(pose==2) hand=act?2:0; else if(pose==3) hand=3; else if(pose==5) hand=act?2:3; else if(pose==6) hand=4; else if(pose==7) hand=5; else if(pose==8) hand=1; else if(pose==9) hand=act?3:0; else if(pose==10) hand=2; else if(pose==11) hand=sd>0.?7:0;
    if(cane&&!seat) hand=8; if(held) hand=(sd>0.)!=kid?9:0; if(push) hand=10; if(sit) hand=11; if(ride||scoot) hand=12; if(lead) hand=sd<0.?13:0; if(seat) hand=tel&&act?2:pose==20?15:14;
    if(run){ th=.62*sw-.25; el=1.65+.2*sw; } else if(walk){ th=(.1+.34*(.5+.8*fract(who.z*29.1)))*sw+.06; el=.22+.22*max(-sd*cos(ph-.5),-.4)+.05; } else { th=-.04+.03*sin(life*.7+sd); el=.22; }
    vec3 d1=vec3(sin(th),-cos(th),.15*sd), d2=vec3(sin(th+el),-cos(th+el),(run?-.28:.02)*sd); T=H+normalize(d1)*L1+normalize(d2)*L2;
    if(hand==1){ T=trunk(vec3(.05,.965+up,.17*sd)); pl=vec3(-.55,0.,sd); }
    else if(hand==2){ T=trunk(vec3(.27,1.15+up,(pose==10?.065:.05)*sd)); pl=vec3(-.2,-1.,.35*sd); }
    else if(hand==3){ T=trunk(vec3(.045,.905+up,.18*sd)); pl=vec3(-1.,0.,.5*sd); }
    else if(hand==4){ T=trunk(act?vec3(.19,1.13+up,-.07*sd):vec3(.16,1.09+up,-.075*sd)); pl=vec3(-.05,-1.,.75*sd); }
    else if(hand==5){ T=trunk(vec3(-.16,.955+up,.035*sd)); pl=vec3(-.35,0.,sd); }
    else if(hand==7){ T=trunk(vec3(.145,1.15+up,.015*sd)); pl=vec3(-.15,-1.,.6*sd); }
    if(hand==9){ T=vec3(.03,.77/S,.245/S*sd); pl=vec3(-.6,-.5,.6*sd); } ${'' /* two hands, one of each, met between them */}
    else if(hand==10){ T=bAid<1.5?vec3(.25,.885,.25*sd):vec3(.34,.975,.15*sd); pl=vec3(-.7,-.6,.5*sd); }
    else if(hand==11){ float f=PI2*fract(uT*.85+who.x), m_=step(.01,go.y); T=bAid>2.5?vec3(.17,.735,.25*sd):vec3(-.02+m_*.17*sin(f),.615-m_*.045*(1.-cos(f)),.28*sd); pl=vec3(-1.,0.,bAid>2.5?.2*sd:.5*sd); }
    if(hand==12){ T=scoot?vec3(.305,1.075,.2*sd):pose==16?vec3(.175,1.115,.255*sd):vec3(.45,1.02,.205*sd); pl=vec3(-.35,-1.,.55*sd); }
    else if(hand==13){ T=vec3(.2,1.11,-.225); pl=vec3(-.6,-.7,-.5); }
    else if(hand==14){ float h_=fract(who.y*17.7); T=trunk(h_<.3?(act?vec3(.19,1.13+up,-.07*sd):vec3(.16,1.09+up,-.075*sd)):vec3(.24,HIP*K+.115,(h_<.65?.03:.1)*sd)); pl=vec3(-.4,-.6,.8*sd); }
    else if(hand==15){ T=vec3(.36/S,.8/S,(act?.03:.13)*sd); if(act&&fract(who.x*7.9+life*.05)<.3) T=trunk(vec3(.2,1.36+up,.05*sd)); pl=vec3(-.35,-.8,.75*sd); }
    tipS=vec3(.2,0.,-.235);
    if(cane){ ${'' /* a stick goes down with the other foot, a little ahead of it, and the hand follows */}
      if(walk){ vec3 f=foot(fract(u0+.02),st,g,.05,0.,0.); tipS=vec3(f.x+.12,max(f.y-ANK,0.),-.25); } T=vec3(mix(.1,tipS.x,.55)+.02,.79+tipS.y*.5,-.235); pl=vec3(-1.,0.,-.5); }
    e=joint(H,T,L1,L2,pl); vec3 u1=normalize(e-H), u2=normalize(T-e);
    u3=hand==1?normalize(vec3(.35,-.9,-.25*sd)):hand==4?normalize(vec3(-.55,act?.25:.1,-.75*sd)):hand==7?normalize(vec3(-.1,.8,.45*sd)):hand==5?u2:hand==9?normalize(kid?u2:vec3(0.,-1.,.12*sd)):hand>=10&&hand<14?normalize(vec3(.75,-.65,0.)):hand>=14?normalize(vec3(1.,-.25,-.45*sd)):normalize(u2+vec3(walk&&hand==0?-.25*sw:0.,hand==2?-.1:-.35,0.));
}
${'' /* somebody at this moment: who they are and what they do, how far and how fast they go, and their body (bodyOf) */}
void stance(vec4 who_, vec2 go_, float body){
  who=who_; go=go_; int b=int(body+.5); bKid=float(b%2); uOld=float(b/2%3); bRun=float(b/6%2); bAid=float(b/12%5); bBag=float(b/60%3); bTall=b/180>0?uTalls.zw:uTalls.xy;
  pose=int(who.w+.5)%32; kid=bKid>.5; K=kid?.84:1.; KA=K; up=HIP*(K-1.); run=pose==4; sit=pose==12; held=pose==13; push=pose==14; ride=pose==15||pose==16; scoot=pose==17; lead=pose==18; seat=pose==19||pose==20; walk=pose==0||run||held||push||lead; tel=pose==2||pose==5||pose==10||(pose==0&&fract(who.x*31.7+who.y*3.1)<.1)||(seat&&fract(who.y*31.3)<(pose==19?.4:.18));
  ${'' /* their height: three even chances added make a bell curve, near enough, cut off at three deviations; 1.668 m is the model's, to
        the crown, and shoes add two centimetres */}
  float bell=(fract(who.x*57.31+who.y*13.7)+fract(who.y*91.7+who.z*3.3)+fract(who.z*43.9+who.x*7.1)-1.5)*2.; S=kid?(held?.58+.13*who.y:.72+.14*who.y):(bTall.x+.02+bTall.y*bell)/1.668;
  float Lc=(push&&bAid<1.5?.84:run?2.3:kid?1.04:uOld>.5?1.02:1.36);
  u0=fract((go.x+go.y*uT)/(Lc*S)+who.x*7.); c1=cos(PI2*u0); s1=sin(PI2*u0); life=uT+who.x*40.;
  st=run?.34:.58; g=st*Lc*.5; spread=run?.03:uOld>.5?.075:.05;
  P.look=.22*sin(life*.31)*smoothstep(.2,.9,sin(life*.23+who.z*9.)); P.cock=0.;
  if(walk){
    float bob=run?-.05-.032*cos(2.*PI2*(u0-.16)):-.02-.02*cos(2.*PI2*(u0-.05));
    float roam=run?1.:.55+1.*fract(who.y*17.3); ${'' /* some roll along on their hips and some hardly */}
    spread*=.5+1.1*fract(who.x*23.9); P.move=vec3(run?.05:.02,bob*K*(run?1.:.75+.5*fract(who.z*19.7)),(run?.012:.026)*s1*roam); P.yawP=.13*c1*roam; P.yawS=(run?-.2:-.15)*cos(PI2*(u0-.04)); P.rollP=(run?.05:.075)*s1*roam; P.rollS=-.035*s1*roam;
    P.lean=run?.17:.03+.03*fract(who.z*23.3); P.nod=.025*cos(2.*PI2*(u0-.14))+(run?.08:0.);
    if(push){ P.lean+=bAid<1.5?.11:.04; P.yawS*=.25; P.look*=.6; }
  } else if(ride||scoot){
    SUP=FRE=vec4(0.); s1=1.; c1=0.; float upr=pose==16?1.:0.; CR=crank(go.x+go.y*uT,S,who.xyz);
    if(scoot){ P.move=vec3(-.05,.115,0.); P.lean=.06; P.yawP=P.yawS=.18; P.rollP=P.rollS=0.; P.nod=0.; }
    else { P.move=vec3(-.135,.99-HIP,0.); P.lean=mix(.86,.34,upr)+.05*(fract(who.x*37.1)-.5); P.rollP=.05*CR.y; P.rollS=-.02*CR.y; P.yawP=P.yawS=0.; P.nod=mix(.12,0.,upr); }
  } else if(seat){
    SUP=FRE=vec4(0.); s1=1.; c1=0.; P.move=vec3(0.,.555/S-HIP*K,0.); P.yawP=P.rollP=P.rollS=0.; P.yawS=.12*sin(life*.13); P.nod=tel?.34:.03; P.lean=pose==19?(tel?.16:-.1)+.03*sin(life*.19):.13+.06*sin(life*.17); if(!tel) P.look*=1.8;
  } else if(sit){
    SUP=FRE=vec4(0.); float go_=step(.01,go.y)*step(bAid,2.5); P.move=vec3(-.04,-.345,0.); P.yawP=P.yawS=P.rollP=P.rollS=P.nod=0.; P.lean=-.05+go_*(.1+.07*sin(PI2*fract(uT*.85+who.x))); s1=1.; c1=0.;
  } else {
    ${'' /* Standing. Each stance says where the two feet are, how far the pelvis has gone over the carrying foot, how far that hip
          is pushed up, how the shoulders answer, and whether the trunk leans ahead or back to keep the weight over the feet. Now and
          then the weight changes legs. */}
    SUP=vec4(-.01,.107,.12,0.); FRE=vec4(.085,.16,.42,0.); float shift=.05, rp=.12, rs=-.07, ln=-.02, ahead=0., drop=.0, still=0.;                     ${'' /* on one hip, the other leg eased out */}
    if(pose==2){ SUP=vec4(.0,.1,.1,0.); FRE=vec4(.05,.12,.3,0.); shift=.032; rp=.07; rs=-.04; ln=.03; ahead=-.015; }                                 ${'' /* looking down, the seat going back as the head comes forward */}
    else if(pose==3){ SUP=vec4(0.,.105,.18,0.); FRE=vec4(.015,.11,.22,0.); shift=.012; rp=.025; rs=-.015; ln=-.075; ahead=.035; }                    ${'' /* on both, knees locked, belly forward, shoulders back */}
    else if(pose==5){ SUP=vec4(-.02,.075,.12,0.); FRE=vec4(.1,-.03,.1,.75); shift=.045; rp=.085; rs=-.05; ln=-.02; still=1.; }                        ${'' /* ankles crossed, the free foot on its toe */}
    else if(pose==6){ SUP=vec4(-.1,.085,.4,0.); FRE=vec4(.16,.07,.02,0.); shift=.03; rp=.06; rs=-.03; ln=-.055; ahead=-.07; drop=.012; still=1.; }    ${'' /* sat back on the rear leg, the other out ahead, arms folded */}
    else if(pose==7){ SUP=vec4(0.,.08,.14,0.); FRE=vec4(0.,.08,.14,0.); shift=.006; rp=.01; rs=0.; ln=.035+.02*sin(life*.9); ahead=-.012+.016*sin(life*.9); } ${'' /* hands behind, rocking a little from heel to toe */}
    else if(pose==8){ SUP=vec4(0.,.185,.3,0.); FRE=vec4(.03,.19,.34,0.); shift=.02; rp=.035; rs=-.03; ln=-.01; drop=.022; }                           ${'' /* planted wide, hands on hips */}
    else if(pose==9){ SUP=vec4(0.,.088,.1,0.); FRE=vec4(-.02,.125,.34,.6); shift=.065; rp=.17; rs=-.1; ln=.02; drop=.008; }                          ${'' /* hanging off one hip, the other knee gone soft and its heel up */}
    else if(pose==10){ SUP=vec4(0.,.1,.05,0.); FRE=vec4(.02,.105,.1,0.); shift=.008; rp=.015; rs=0.; ln=.085; ahead=-.045; drop=.006; }              ${'' /* bent over a telephone in both hands, the hips behind the heels */}
    else if(pose==11){ SUP=vec4(.0,.09,.14,0.); FRE=vec4(.05,.12,.26,.0); shift=.03; rp=.05; rs=-.085; ln=-.01; }                                    ${'' /* leaning away from the bag that hangs on the other side */}
    float q=sin(life*.16+who.y*6.), side=(who.x>.5?1.:-1.)*(still>.5?1.:clamp(q*9.+3.,-1.,1.)), br=sin(life*1.5)*.5+.5; if(pose==11) side=1.;
    P.move=vec3(ahead,-.012-drop-.02*(1.-abs(side)),shift*side); P.rollP=rp*side; P.rollS=rs*side; P.yawP=-rp*.8*side; P.yawS=.08*side; P.lean=ln+.006*br; P.nod=pose==2||pose==5?.3:pose==10?.38:0.; P.cock=-rs*.75*side; s1=side; c1=0.;
    if(P.nod>.1) P.look*=.2;
  }
  if(uOld>.5){ P.lean+=.055; P.move.y-=.012; P.move.x-=.012; }
}
${'' /* one cell of six of their pose: the trunk, the head, two legs, two arms */}
void cellOf(int cell, out vec4 o0, out vec4 o1, out vec4 o2, out vec4 o3){
  if(cell==0){
    ${'' /* whether each hand has a telephone in it */}
    o0=vec4(P.move,S); o1=vec4(P.yawP,P.yawS,P.rollP,P.rollS); vec3 H,e,T,u3,tipS; if(uOld>1.5) arm(-1.,H,e,T,u3,tipS); o2=vec4(tipS,P.lean); o3=vec4(tel?(who.y>.5?1.:-1.):0.,walk?1.:0.,0.,0.);
  } else if(cell==1){
    ${'' /* the head rides level on the neck and looks where it likes; hair below it lags: two sides of its turn, and the third is square to both */}
    o0=vec4(trunk(vec3(0.,1.375+up,0.)),walk?.03*cos(2.*PI2*(u0-.3))+(run?.07:.0):0.); vec3 x=vec3(1.,0.,0.), y=vec3(0.,1.,0.);
    x=roll(yaw(tip(x,-P.nod),P.look+P.yawS*.25),P.cock+P.rollS*.3); y=roll(yaw(tip(y,-P.nod),P.look+P.yawS*.25),P.cock+P.rollS*.3); o1=vec4(x,.02*s1*(walk?1.:0.)); o2=vec4(y,0.); o3=vec4(0.);
  } else if(cell<4){ vec3 H,k,T; float r,yw; leg(cell==2?1.:-1.,H,k,T,r,yw); o0=vec4(H,r); o1=vec4(k,yw); o2=vec4(T,0.); o3=vec4(0.); }
  else { vec3 H,e,T,u3,tipS; arm(cell==4?1.:-1.,H,e,T,u3,tipS); o0=vec4(H,0.); o1=vec4(e,0.); o2=vec4(T,0.); o3=vec4(u3,0.); }
}
`;
export const POSE_F = /* glsl */ `
precision highp float; precision highp int;
flat in vec4 vWho; flat in vec3 vGo; in float vCell; uniform float uT; uniform vec4 uTalls; ${'' /* women's mean and spread, then men's */}
layout(location=0) out vec4 o0; layout(location=1) out vec4 o1; layout(location=2) out vec4 o2; layout(location=3) out vec4 o3;
${SHAPE}
${POSE_GLSL}
void main(){ stance(vWho,vGo.xy,vGo.z); cellOf(int(vCell),o0,o1,o2,o3); }`;

export const FOLK_V = /* glsl */ `
attribute vec4 a; attribute vec3 b; attribute vec2 shade;
${'' /* TOGETHER (folk/city.ts): every model and level in one geometry and everybody in one call, each a draw of its own whose number is
      their place in the table; what is otherwise uniform of a model is looked up (models.ts `tableOf`), and the pose is worked out here and
      not in a texture. With few people that is much the quicker: a pass that draws textures the next one's vertices read holds the whole
      frame up (3 ms of it), which only thousands of people repay. */}
#ifdef TOGETHER
#ifndef GL_ANGLE_multi_draw
#define gl_DrawID _gl_DrawID
uniform int _gl_DrawID;
#endif
uniform highp sampler2D uModels; uniform vec4 uTalls; varying float vModel; float uKid, uAged, uThing; vec3 uBand;
#else
uniform float uFirst, uKid, uAged, uThing; uniform vec3 uBand; uniform highp sampler2D uPose0, uPose1, uPose2, uPose3;
#endif
uniform highp sampler2D uFolk; varying vec2 vFL; ${'' /* this mesh's first in the table of people; how far faded in somebody is, and the light of their street's lamps */}
uniform float uPpm, uT; uniform vec3 uEye;
varying vec3 vW, vR, vM, vH;
${SHAPE}
#ifdef TOGETHER
${POSE_GLSL}
#define CELL(n,a,b,c,d) vec4 a,b,c,d; cellOf(n,a,b,c,d);
#else
ivec2 C0;
#define CELL(n,a,b,c,d) vec4 a=texelFetch(uPose0,C0+ivec2(n,0),0), b=texelFetch(uPose1,C0+ivec2(n,0),0), c=texelFetch(uPose2,C0+ivec2(n,0),0), d=texelFetch(uPose3,C0+ivec2(n,0),0);
#endif
void main(){
#ifdef TOGETHER
  int id=gl_DrawID;
#else
  int id=int(uFirst+.5)+gl_InstanceID;
#endif
  ivec2 mine=ivec2(id%${ACROSS},id/${ACROSS}), c0=ivec2(mine.x*6,mine.y); mine.x*=4; vec4 more=texelFetch(uFolk,mine+ivec2(3,0),0); vec4 at=texelFetch(uFolk,mine,0), who=texelFetch(uFolk,mine+ivec2(1,0),0); vec4 go=texelFetch(uFolk,mine+ivec2(2,0),0); vFL=vec2(fract(go.x)/.98,floor(go.x)/63.);
#ifdef TOGETHER
  int mo=int(more.y+.5); vModel=more.y; vec4 mb=texelFetch(uModels,ivec2(int(more.z+.5),mo),0), mk=texelFetch(uModels,ivec2(7,mo),0); uBand=mb.xyz; uThing=mb.w; uKid=mk.x; uAged=mk.y;
#else
  C0=c0;
#endif
  vec3 wp=vec3(at.x,0.,at.y); float ppm=uPpm/max(distance(uEye,wp+vec3(0.,1.,0.)),.1);
  ${'' /* how far along its slide each vertex is: all within this level's band, some sooner than others, so the mesh melts and does not lurch */}
  float w=uBand.z>.5?0.:clamp((uBand.x-ppm)/(uBand.x-uBand.y),0.,1.); w=smoothstep(0.,1.,clamp(w*1.6-.6*fract(a.x*71.3+a.y*37.7+a.z*19.1),0.,1.));
  vec3 p=mix(a.xyz,b,w), R=p; int mat=int(a.w/8.+.01), ch=int(a.w+.5)-mat*8; float sd=ch==2||ch==4?1.:-1.;

  bool kid=uKid>.5; K=kid?.84:1.; KA=K; uOld=uThing<-.5?float(int(more.x+.5)/2%3):uAged; ${'' /* what is worn goes with its wearer's back */} int face=int(who.w+.5)/32;
#ifdef TOGETHER
  stance(who,go.zw,more.x);
#endif
  CELL(0,t0,t1,t2,t3) float S=t0.w; P.move=t0.xyz; P.yawP=t1.x; P.yawS=t1.y; P.rollP=t1.z; P.rollS=t1.w; P.lean=t2.w;
  ${'' /* --- a child's shorter legs and arms, in the rest pose --- */}
  if(ch==2||ch==3) p.y*=mix(1.,K,smoothstep(.0,.12,p.y)); else { if(ch>3&&ch<6) p.y=SHO+(p.y-SHO)*KA; if(kid&&ch==6) p.y=p.y>.9?p.y+HIP*(K-1.):p.y*K; else p.y+=HIP*(K-1.); }
  float up=HIP*(K-1.);
  vec3 q;
  if(uThing>.5){ ${'' /* a bicycle or a scooter: its wheels turn with the street, its cranks with the rider's feet */}
    float dist=go.z+go.w*uT; vec2 o, c; q=vec3(R.x,R.y,R.z);
    if(ch==2||ch==3){ bool sc=uThing>1.5; float rad=sc?.11:.34; o=vec2((sc?.42:.52)*(ch==2?-1.:1.),sc?.09:.326); float an=mod(dist/(rad*S),6.2832); c=vec2(cos(an),-sin(an)); }
    else if(ch==4){ o=vec2(0.,.28); c=crank(dist,S,who.xyz); }
    if(ch<5){ vec2 d=q.xy-o; q.xy=o+d.x*c+d.y*vec2(-c.y,c.x); }
  }
  else if(ch==0) q=trunk(p);
  else if(ch==1){
    CELL(1,n,x,y,z_)
    vec3 l=p-vec3(0.,1.375+up,0.); float hs=kid?1.24:1.02*pow(S,-.6); l*=hs; if(mat==2){ float lo=smoothstep(.06,-.2,l.y); l.x-=lo*n.w; l.z-=lo*x.w; }
    ${'' /* faces differ in how broad the jaw is, and the whole head a little; hair, hat and spectacles go with it */}
    float jw=float((face/32)%8)/7.-.5; l.z*=1.+.05*jw+.17*jw*smoothstep(.16,.03,l.y/hs)*smoothstep(-.03,.03,l.y);
    q=n.xyz+x.xyz*l.x+y.xyz*l.y+cross(x.xyz,y.xyz)*l.z;
  }
  else if(ch==2||ch==3||ch==6){
    vec3 acc=vec3(0.); float side6=smoothstep(-.11,.11,p.z);
    for(int i=0;i<2;i++){
      float s=ch==6?(i==0?1.:-1.):sd; CELL((s>0.?2:3),h,kn,an,z_) vec3 H0=vec3(0.,HIP*K,.079*s), H=h.xyz, k=kn.xyz, T=an.xyz, ut=normalize(k-H), us=normalize(T-k); float r=h.w, yw=kn.w;
      if(ch==6){ ${'' /* a skirt is carried by the thigh on each side, and hangs */}
        vec3 l=p-H0; float d=smoothstep(.02,-.3,l.y); vec3 uu=normalize(mix(ut,normalize(mix(T-H,k-H,.35)),smoothstep(-.2,-.5,l.y))); uu=normalize(uu*(t3.y>.5?vec3(.8,1.,1.):vec3(.85,1.,.8))); vec3 m=H+hang(l,uu); acc+=mix(trunk(p),m,d)*(i==0?side6:1.-side6); continue; }
      vec3 thigh=H+hang(p-H0,ut), shin=k+hang(p-vec3(0.,KNEE*K,.079*s),us), ft=T+yaw(tip(p-vec3(0.,ANK*K,.079*s),r),-yw);
      float wk=smoothstep(.055,-.055,p.y-KNEE*K), wf=smoothstep(.14,.085,p.y/K), wh=smoothstep(.0,.07,p.y-HIP*K+.03);
      q=mix(mix(mix(thigh,shin,wk),ft,wf),trunk(p),wh); break;
    }
    if(ch==6) q=acc;
  }
  else if(ch==7) q=p;
  else {
    CELL((sd>0.?4:5),aH,aE,aT,aU) vec3 S0=vec3(0.,SHO+up,.15*sd), H=aH.xyz, e=aE.xyz, T=aT.xyz, u3=aU.xyz, tipS=t2.xyz, u1=normalize(e-H), u2=normalize(T-e);
    vec3 pa=H+hang(p-S0,u1), pf=e+hang(p-vec3(0.,ELB-SHO,0.)*KA-S0,u2), lo=p-vec3(0.,WRI-SHO,0.)*KA-S0; 
    vec3 pw=T+hang(lo,u3);
    q=mix(mix(pa,pf,smoothstep(.05,-.05,p.y-up-(SHO+(ELB-SHO)*KA))),pw,smoothstep(.02,-.03,lo.y));
    if(mat==13) q=mix(tipS,T+vec3(.0,-.05,0.),min(p.y,.75)/.75)+vec3(p.x,max(p.y-.75,0.),p.z+.17693);
    else ${'' /* the shoulder belongs to the trunk near the neck and to the arm past its corner, and changes smoothly between */}
    q=mix(trunk(p),q,smoothstep(.08,.19,abs(p.z)+1.25*max(1.245-(p.y-up),0.)));
  }
  if(uThing<.5&&mat==8&&t3.x*sd<.5) q=trunk(vec3(0.,1.1+up,0.)); ${'' /* no telephone */}
  q*=S; q.y+=q.x*go.y; q=yaw(q,at.z); ${'' /* whoever is on wheels tilts with the hill */} vec3 W=wp+vec3(q.x,q.y+at.w,-q.z);
  vR=R; vM=vec3(float(mat)+float(ch)*.1+.05,mix(shade.x,shade.y,w),float(face)); vH=who.xyz; vW=W; gl_Position=projectionMatrix*viewMatrix*vec4(W,1.);
}`;

const toneOf = (S: [number, string][]) => `vec3 tone(float h){ float a=h*95.-50.; vec3 c=${rgb(S[0][1])}; ${S.slice(1).map(([d, c], i) => `c=mix(c,${rgb(c)},clamp((a-(${S[i][0].toFixed(1)}))/${(d - S[i][0]).toFixed(1)},0.,1.));`).join(' ')} return c; }`;
export const FOLK_F = /* glsl */ `
varying vec3 vW, vR, vM, vH; uniform float uT, uWire, uMute;
#ifdef TOGETHER
uniform highp sampler2D uModels; varying float vModel; vec4 uPaint, uMore; float uBag, uThing, uKid, uRun;
#else
uniform vec4 uPaint, uMore; uniform float uBag, uThing, uKid, uRun;
#endif
varying vec2 vFL;
${'' /* uPaint: glasses, top, legs, and whether top and skirt are one dress */}
#ifdef DARK
${table(OUTFITS_DARK)}
#else
${table(OUTFITS)}
#endif
const vec3 HAIR_C[8]=vec3[8](${HAIR_C.map((c) => `vec3(${c.map((v) => v.toFixed(3)).join(',')})`).join(',')});
#ifdef TOGETHER
${toneOf(SKIN_CITY)}
#else
${toneOf(SKIN)}
#endif
${'' /* how much of a pixel a shape covers, from its distance d and its own least width s: a shape finer than a pixel fades, and does not crawl */}
float ink(float d, float s){ float w=max(fwidth(vR.y)+fwidth(vR.z)*.5,1e-5)*.75; return (1.-smoothstep(-w,w,d))*min(1.,s/w); }
float cut6(vec2 q, vec2 r){ q=abs(q)/r; return (max(q.y,dot(q,vec2(.86,.5)))-1.)*min(r.x,r.y); } ${'' /* a six-sided eye, cut as paper is */}
float line(vec2 q, vec2 a, vec2 b, float r){ vec2 d=b-a; return length(q-a-d*clamp(dot(q-a,d)/dot(d,d),0.,1.))-r; }
vec3 muted(vec3 c){ ${'' /* the palette of a flat-coloured picture: nothing black, nothing loud, all a little warm */}
  float l=dot(c,vec3(.3,.55,.15)); c=mix(c,vec3(l),.22)*vec3(1.03,1.,.93); return c*.92+vec3(.014,.014,.018); }
vec3 calm(vec3 c){ return mix(c,vec3(dot(c,vec3(.3,.55,.15))),.2)*.95+vec3(.006,.006,.008); }
float w_(float y){ return .034+.03*smoothstep(1.32,1.05,y); } ${'' /* how wide an open jacket stands open, at a height */}
vec3 dark(vec3 c){ return dot(c,vec3(.33))<.03?c*1.9+.012:c*vec3(.5,.49,.56); } ${'' /* a colour's darker partner (a lighter one for near black) */}
void main(){
  if(vFL.x<fract(52.9829*fract(dot(gl_FragCoord.xy,vec2(.06711056,.00583715))))) discard;
#ifdef TOGETHER
  { int mo=int(vModel+.5); vec4 k=texelFetch(uModels,ivec2(7,mo),0); uKid=k.x; uRun=k.z; uBag=k.w; uThing=texelFetch(uModels,ivec2(0,mo),0).w; uMore=texelFetch(uModels,ivec2(8,mo),0); uPaint=texelFetch(uModels,ivec2(9,mo),0); }
#endif
  float h1=vH.x, h2=vH.y, h3=vH.z; int m=int(vM.x); float chn=floor(fract(vM.x)*10.); vec3 r=vR, sk=tone(h3), al; int fit=int(fract(h1*7.3)*12.)*4; vec3 top=WEAR_C[fit], bot=WEAR_C[fit+1], acc=WEAR_C[fit+2], sho=WEAR_C[fit+3]; top=calm(top); bot=calm(bot); acc=calm(acc); sho=calm(sho); int face=int(vM.z+.5), age=(face/1024)%4; float fold=float((face/8)%4)/3.; bool pale=(face/4096)%2==1, pass=face>=8192; vec3 hr=calm(HAIR_C[face%8]*(.85+.3*fract(h2*9.1)));
  vec3 N=normalize(cross(dFdx(vW),dFdy(vW))); if(dot(N,cameraPosition-vW)<0.) N=-N; float az=abs(r.z);
  ${'' /* the skull where hair or a scarf lies over it is painted as they are, and so is what of a spectacle's arm is behind the ear: where the locks
        part, or as the mesh melts, no speck of skin shows through. uMore.w: 0 hair, 1 bald but for the sides, 2 a headscarf */}
  if(uThing<.5&&chn==1.&&((m==1&&((r.x<-.04&&r.y>1.47)||r.y>1.605)&&(uMore.w!=1.||(r.x<-.04&&r.y<1.58)))||(m==9&&r.x<-.022))) m=uMore.w>1.5?6:2;
  if(m==0||m==1) al=sk;
  if(m==0&&uMore.x>.5&&chn>1.5&&chn<3.5&&r.y<.285) al=abs(r.y-.262)<.008||abs(r.y-.238)<.008?acc:vec3(.72,.7,.64);
  if(m==0){ if(chn<.5&&r.y>1.343+.2*az-.1*max(r.x,0.)) al=sk*vec3(.84,.79,.77); } ${'' /* the jaw's shadow on the neck, one clean shape */}
  else if(m==1){
    ${'' /* the face: a few shapes, no whites to the eyes, and a temper of its own in the brows and mouth */}
    float ey=1.5035, W=uKid>.5?.0235:.0215, mood=fract(h1*13.7);
    ${'' /* three tempers: neutral for nine in twenty, pleased for seven, intent on something for four; a child is pleased twice as often */}
    float glad=step(uKid>.5?.3:.45,mood)*(1.-step(.8,mood)), keen=step(.8,mood), bl=step(.985,fract(uT*.19+h1*5.)); if(r.x>.03){
      al=mix(al,mix(sk,vec3(.62,.16,.12),.34),.17*ink(length(vec3((az-.058)/1.3,r.y-1.466,min(r.x-.086,0.)*.55))-.0145,.0145));
      ${'' /* The eye, in units of half its own width: u from the nose (-1) to the temple (1), v up. A heavy upper lid, the white a sliver to
            each side under it, and the pupil hung from the lid, never whole. How far the lid is drawn down is each person's. */}
      float u=(az-.0405)/W, v=(r.y-ey)/W-.07*u, pin=1.-u*u, open=mix(-.02,.34,fract(h2*23.))+.08*glad-.1*keen, glance=.2*clamp(sin(uT*.37+h2*30.)*3.,-1.,1.)*(r.z>0.?1.:-1.);
      float crown=mix(u<-.7?.1+(u+1.):u<.1?.4+.14*(u+.7):.51-.57*(u-.1),.3+.1*u-.16*u*u,fold*.85), lash=mix(.7,1.,fract(h3*37.)), edge=bl>.5?-.28*pin:open*pin*mix(1.,.82,fold), top_=edge+max(crown*lash,.02), low=-.5*clamp((.95-abs(u))/.5,0.,1.);
      al=mix(al,mix(sk*vec3(.86,.81,.79),sk,fold*.88),ink(max(max(v-top_-.34*pin-.06,top_-v),abs(u)-.94)*W,.004)); ${'' /* the hood between the lid and the brow */}
      if(bl<.5){ al=mix(al,vec3(.74,.77,.7),ink(max(max(v-edge-.05,low-v),abs(u)-.95)*W,.0016)); ${'' /* the whites go first with distance, so that an eye far off is a dark mark and not a pale one */}
        float P=abs(u-glance)-mix(.38,.56,clamp((v+.5)/.5,0.,1.)); vec3 iris=pale?mix(vec3(.05,.045,.03),vec3(.05,.1,.12),step(.5,fract(h2*41.))):vec3(.018,.014,.013); al=mix(al,iris,ink(max(max(v-edge-.05,max(low,-.47)-v),P)*W,.012)); al=mix(al,vec3(.01),ink(max(abs(u-glance)-.24,max(v-edge-.05,-.3-v))*W,.004)); }
      al=mix(al,vec3(.012,.01,.013),ink(max(max(v-top_,edge-v),abs(u)-1.)*W,.009));
      ${'' /* a brow is a wedge: blunt by the nose, up to a corner halfway, and down to a point at the temple */}
      float t=(az-.0175)/.049, base=ey+.0225+.0022*glad-.0026*keen, mid=base+(t<.5?.0068*t/.5:.0068-.0062*(t-.5)/.5), th=(t<.5?.0034:mix(.0034,.0004,(t-.5)/.5))*(.8+.5*fract(h2*5.3));
      al=mix(al,hr*.55,ink(max(abs(r.y-mid)-th,max(-t,t-1.)*.049),.004));
      ${'' /* years: a fold from the nose to beside the mouth, then one under each eye and one on the brow; cut shapes, as the rest is */}
      if(age>1){ vec3 ln=sk*vec3(.84,.79,.77); float yk=(1.466-r.y)/.032, xk=.0165+.016*yk; al=mix(al,ln,(age>2?1.:.55)*ink(max(abs(az-xk)-.0023*(1.15-yk),max(-yk,yk-1.)*.032),.0023));
        if(age>2){ al=mix(al,ln,ink(max(abs(v+.86+.16*u-.25*u*u)*W-.0019*(1.-u*u),(abs(u)-.95)*W),.0019)); al=mix(al,ln,.8*ink(max(abs(r.y-1.5745)-.0013,az-.036),.0013)); } }
      ${'' /* lips: the upper thin and dark, the lower a wide shape cut straight beneath; one corner a little higher than the other */}
      float M=.0245+.002*glad-.002*keen, lean=(fract(h2*19.7)>.5?1.:-1.)*r.z/M, k=az/M, lift=(.0034*glad+.0004)*k*k+.0012*lean*(.4+glad), y=r.y-1.4335-lift, full=(.72+.55*fract(h2*3.3))*(age>2?.74:1.), hl=.0092*full*(1.-.25*keen);
      vec3 rose=mix(sk,vec3(.56,.1,.1),.26+.34*step(.55,fract(h2*3.3)));
      al=mix(al,sk*vec3(.86,.81,.79),ink(max(max(-y-hl-.0028,y+hl),az-M*.55),.003));
      al=mix(al,rose,ink(max(max(y,-y-hl),az-M*(1.+.42*y/hl)),.005)); al=mix(al,rose*vec3(.66,.6,.62),ink(max(abs(y-.0004)-.0021*(1.1-k*.6),az-M),.002));
    }
    ${'' /* the nose: nothing drawn down it, only its tip a shade deeper, and beneath */}
    vec3 rn=normalize(cross(dFdx(vR),dFdy(vR))); if(r.x>.095&&az<.0137&&r.y<1.532&&r.y>1.4665){ float tp=max(r.y-1.489-.0016*step(az,.0066),az-.0137); if(tp<0.) al=sk*vec3(.9,.86,.84); else if(abs(rn.z)>.6) al=sk*vec3(.95,.93,.92); if(abs(rn.y)>.8&&r.y<1.4745) al=sk*vec3(.78,.72,.7); }
    if(az>.093&&r.x<.03) al=mix(sk,vec3(.6,.2,.16),.14);
  }
  else if(m==2){ al=hr; if(r.y<1.43&&r.x<.0) al*=.88; }
  else if(m==3){
    bool dress=uPaint.w>.5&&uPaint.w<1.5, arm=chn>3.5&&chn<5.5, front=r.x>.0; al=top; vec3 d=dark(top), tee=dot(top,vec3(.33))>.35?vec3(.03,.031,.038):vec3(.75,.73,.67); float pt=uPaint.y;
    if(!arm&&r.y>1.322) al=d; if(arm&&pt<9.5&&pt!=4.&&uMore.z>0.&&r.y<uMore.z+.022) al=d; ${'' /* a collar and cuffs in the darker partner */}
    if(pt==1.){ if(!arm&&r.x>.05) al=mix(al,d,ink(max(az-.052,abs(r.y-1.135)-.058),.05)); if(!arm&&r.y<1.008) al=d; if(arm&&(r.y<.955||abs(az-.143+.25*(1.29-r.y))<.011*smoothstep(1.19,1.29,r.y))) al=d; }
    if(pt==2.) al=mix(al,d,ink(abs(fract(r.y*14.)-.5)/14.-.0125,.0125));
    if(pt==4.){ al=h1<.6?vec3(.8,.2,.02):vec3(.58,.68,.05); d=vec3(.03,.045,.09); if(r.y<1.0&&!arm) al=d; else if(abs(r.y-1.085)<.017||(!arm&&abs(az-.09)<.014&&r.y>1.085)) al=vec3(.6,.62,.6); if(!arm&&r.y>1.3) al=d; }
    if(pt==6.){ ${'' /* leaves cut from paper, strewn: each place on the cloth has one, turned its own way, in the accent or the darker partner */}
      vec2 g=vec2(arm?atan(r.x,az-.185)*.045:atan(r.z,r.x)*.14,r.y)*13.; g.x+=.5*mod(floor(g.y),2.); vec2 c=floor(g), f=fract(g)-.5; float t=h21(c+h1*40.)*6.28, k=h21(c+7.3); f=vec2(f.x*cos(t)+f.y*sin(t),f.y*cos(t)-f.x*sin(t));
      float leaf=max(abs(f.x)*1.9+abs(f.y)*.85-.36,-(abs(f.x)-.018)); al=mix(al,k<.55?acc:d,ink(leaf/13.,.016)); if(!arm&&front&&az<.045*smoothstep(1.2,1.33,r.y)) al=sk; }
    if(pt==7.){ float y=r.y+(arm?0.:.12*r.z); if(arm?r.z>0.:y<1.145) al=acc; if(uRun>.5&&!arm&&abs(y-1.145)<.008) al=d; }
    if(pt==8.&&!arm&&r.x>.04){ vec2 q=vec2(r.z,r.y-1.16); float c=length(q)-.058; al=mix(al,acc,ink(c,.05)); al=mix(al,bot,ink(max(c,q.y-.35*q.x+.008),.04)); }
    if(pt==9.||pt==11.) al=mix(al,pt==11.?dark(top)*.8:acc,ink(abs(fract(r.y*26.)-.5)/26.-.0062,.006));
    if(pt==13.){ vec2 g=vec2(chn>5.5?atan(r.z,r.x)*.17:atan(r.z,r.x)*.13,r.y)*24.; g.x+=.5*mod(floor(g.y),2.); al=mix(al,dot(top,vec3(.33))>.3?d*.6:acc,ink((length(fract(g)-.5)-.2)/24.,.008)); }
    if((pt==10.||pt==14.)&&!arm){ ${'' /* open: a tee and trousers within, and a lapel folded back on each side */}
      float w=.03+.03*smoothstep(1.32,1.05,r.y); vec3 in_=pt==14.?mix(tee,dot(tee,vec3(1.))>1.?vec3(.05,.07,.14):vec3(.7),ink(abs(fract(r.y*24.)-.5)/24.-.0068,.007)):tee; if(front&&az<w) al=r.y>.995||(pt==14.&&r.y>.95)?in_:bot*.8; else if(front&&r.y>1.1&&az<w+.034*smoothstep(1.1,1.2,r.y)) al=d; else if(front&&az<w+.004) al=d; if(front&&r.y>1.316&&az<w) al=tee*.8; }
    if(pt==14.&&!arm&&front){ vec2 a_=abs(vec2(az-.105,r.y-.985))-vec2(.036,.042), b_=abs(vec2(az-.1,r.y-1.19))-vec2(.026,.03); float e_=min(max(a_.x,a_.y),max(b_.x,b_.y)); if(az>w_(r.y)) al=mix(al,mix(top,d,.45),ink(e_,.03)); if(az>w_(r.y)&&(abs(r.y-1.02)<.003&&a_.x<0.||abs(r.y-1.212)<.003&&b_.x<0.)) al=d; }
    if(pt==15.){ ${'' /* a trench: crossed over in front, a broad collar, two rows of buttons, a belt with its buckle */}
      float open_=.07*smoothstep(1.17,1.33,r.y); if(!arm&&front&&az<open_) al=tee; else if(!arm&&front&&r.y>1.17&&az<open_+.045*smoothstep(1.15,1.24,r.y)) al=d; else if(!arm&&front&&r.y<1.2&&abs(r.z+.05)<.0022) al=d;
      if(!arm&&front) for(int i=0;i<4;i++) if(length(vec2(az-.032,r.y-(1.125-.075*float(i)*(i>1?1.35:1.))))<.0075) al=d*.6; if(!arm&&abs(r.y-1.008)<.02) al=front&&az<.02?acc:d; if(arm&&abs(r.y-.885)<.011) al=d; if(!arm&&abs(r.y-1.225)<.0025&&!front) al=d; }
    if(pt==16.){ if(!arm&&front) al=mix(al,acc,ink(abs(r.z)-.0035,.0035)); if(!arm&&r.y<1.022) al=d; if(!arm&&front&&az>.05&&abs(r.y-1.09+.5*(az-.09))<.003&&az<.12) al=d; if(!arm&&r.y>1.345) al=top; }
    if(pt==5.&&!arm&&front){ ${'' /* a shirt done up, its buttons on a placket */} if(az<.0135) al=mix(top,d,.3); if(az<.0045&&abs(fract(r.y*15.)-.5)<.07) al=d; }
    if(pt==17.&&(arm||r.y<1.33)){ ${'' /* quilted: seams across, and a zip */} al=mix(al,d,ink(abs(fract(r.y*13.)-.5)/13.-.0024,.0024)); if(!arm&&front&&abs(r.z)<.0035) al=acc; }
    if(pt==11.&&!arm){ vec3 den=bot; bool bib=front&&az<.082&&r.y<1.205, str=abs(az-.07)<.0125&&r.y>1.1; if(bib||r.y<1.035) al=bib&&r.y>1.19?dark(den):den; if(str) al=den; if(front&&length(vec2(az-.07,r.y-1.19))<.009) al=acc; if(front&&az<.036&&abs(r.y-1.125)<.024) al=dark(den); }
    if(pt==12.){ float y=abs(r.y-1.165); al=y<.03?acc:y<.043?d:al; }
    if(dress&&pt<12.5){ al=top; if(chn>5.5&&r.y<.325) al=d; }
  }
  else if(m==4){ al=bot; vec3 d=dark(bot); bool leg=chn>1.5&&chn<3.5; if(r.y>.995) al=d; if(uPaint.z==1.){ float n=floor(r.y/.088), y=r.y-(n+.5)*.088; if(leg&&r.x>.0&&r.y>.34&&r.y<.72){ float x=az-.079+.012*sin(n*3.+step(0.,r.z)*2.); al=mix(al,sk*.95,ink(max(abs(y+.003)*3.2+abs(x)-.03,-1.),.01)); } }
    if(uPaint.z==2.&&leg&&r.y<.16) al=mix(bot,vec3(.5),.3); if(uPaint.z==3.&&abs(r.x-.003)<.0115&&az>.085) al=acc; if(uPaint.z==5.&&leg&&az>.098&&abs(r.y-.645)<.062) al=abs(r.y-.69)<.0035||r.y>.702?d:mix(bot,d,.35); if(uPaint.z==6.&&r.x>0.){ if(chn>5.5){ if(abs(fract(r.y*22.)-.5)<.17&&abs(r.z)<.0075) al=acc; else if(abs(abs(r.z)-.017)<.0016) al=d; } else if(!leg&&az<.0025&&r.y<.995) al=d; }
    if(uPaint.z==4.&&leg&&r.x>.0) al=mix(al,d,ink(abs(az-.08)-.0022,.0022)); }
  else if(m==5){ al=sho; if(r.y<uMore.y) al=vec3(.66,.64,.58); else if(r.x>.03&&abs(az-.082)<.019&&r.y>.05&&r.y<.15) al=fract(r.x*34.)<.5&&r.x<.1?dark(sho):mix(sho,vec3(.66,.64,.58),.75); else if(uMore.y>.025&&r.x<-.045) al=acc; }
  else if(m==6){ al=acc; if(uPaint.w==6.){ ${'' /* a helmet: a plain shell with its vents */} float f=fract(h2*11.3); al=calm(f<.3?vec3(.62,.61,.58):f<.6?vec3(.035,.036,.04):f<.8?acc:top); if(r.y>1.615&&abs(fract(r.z*21.+.5)-.5)<.16&&r.x>-.1&&r.x<.085) al=al*.3+.004; } if(uPaint.w<.5&&r.x>.118&&r.y<1.61) al=dark(al); if(uPaint.w==2.){ al=vec3(.5,.37,.19); if(r.y>1.605&&r.y<1.638&&length(r.xz)<.15) al=vec3(.05,.045,.05); } if(uPaint.w==3.) al=fract(h2*7.7)<.6||dot(bot,vec3(.33))>.3?dark(top):dark(bot); if(uPaint.w==5.&&r.y<1.615) al=dark(al); }
  else if(m==7){ al=mix(acc,vec3(.33,.17,.07),step(.55,fract(h3*13.))); if(r.x<-.2&&abs(r.y-1.08)<.01) al=dark(al); }
  else if(m==18){ ${'' /* a kaffiyeh: a net of black, or one in five of red, on white, leaves between, and two bars along its rim */}
    vec3 w=vec3(.66,.65,.61), k=fract(h2*37.7)<.2?vec3(.46,.03,.03):vec3(.022,.022,.026); float an=atan(r.z,r.x), co=max(cos(an),0.), rim=r.y-(1.262-.15*co*co*co), u=an*.125, v=r.y; al=w;
    vec2 g=vec2(u+v,u-v)*26.; vec2 f=abs(fract(g)-.5); al=mix(al,k,ink((.5-max(f.x,f.y))/26.-.0034,.0034)); al=mix(al,k,ink((max(f.x,f.y)-.17)/26.,.006)*.85);
    if(rim<.034) al=rim>.027||(rim<.019&&rim>.008)?k:w; if(!gl_FrontFacing) al=mix(w,k,.35); }
  else if(m==17) al=r.x>0.?vec3(.85):vec3(.5,.03,.02);
  else if(m==15&&uThing>.5){ float f=fract(h2*19.3); al=calm(f<.34?vec3(.03,.032,.036):f<.48?vec3(.62,.61,.57):f<.62?vec3(.42,.05,.04):f<.76?vec3(.05,.15,.36):f<.88?vec3(.1,.27,.24):vec3(.62,.42,.1)); }
  else if(m==14) al=vec3(.13,.135,.145);
  else if(m==16) al=vec3(.028,.028,.032);
  else if(m==15) al=mix(dark(bot),acc,step(.45,fract(h2*19.)));
  else if(m==13) al=r.y>.73?vec3(.03,.028,.028):vec3(.2,.1,.045);
  else if(m==11) al=vec3(.62,.38,.1);
  else if(m==12) al=dot(top,vec3(.33))>.35?vec3(.03,.031,.038):vec3(.75,.73,.67);
  else if(m==8) al=vec3(.03,.032,.038);
  else if(m==9) al=uPaint.x>1.5?vec3(.035,.03,.034):mix(vec3(.5,.1,.07),vec3(.3,.17,.06),step(.5,h1));
  else if(m==10) al=mix(vec3(.035,.035,.045),vec3(.1,.1,.11),smoothstep(1.53,1.485,r.y));
  if(pass&&(m==3||m==12||m==0)&&chn<.5&&r.x>0.&&r.y>1.03){ ${'' /* a pass on a ribbon */} float rb=abs(az-.066*smoothstep(1.06,1.31,r.y))-.0042; if(r.y>1.1&&r.y<1.33) al=mix(al,acc,ink(rb,.0042)); if(az<.021&&r.y<1.105&&r.y>1.045) al=r.y<1.098&&az<.018?vec3(.78,.77,.73):acc*.7; }
  ${'' /* straps: a pair for a pack, one across the body for a bag */}
  if(m==3&&chn<.5&&uBag>.5){ vec3 st=dark(mix(acc,vec3(.33,.17,.07),step(.55,fract(h3*13.)))); if(uBag>1.5?(abs(az-.088)<.017&&r.x>0.&&r.y>1.05):abs(r.z*.8-(r.y-1.19)*.62)<.011) al=st; }
  if(!gl_FrontFacing){ if(abs(dot(N,normalize(cameraPosition-vW)))<.35) discard; al*=vec3(.5,.49,.55); } ${'' /* inside a sleeve, a hem, a fall of hair; edge on, it would only draw a dark line round the limb */}
  ${'' /* light: the planes are only just told apart, for the picture is made of flat shapes; the sky's light comes from above */}
  N=normalize(mix(N,normalize(vec3(uSunDir.x*.55,.75,uSunDir.z*.55)),m==1?.94:m==2||m==6?.8:.72)); vec3 c=lit(al,N,vW,vM.y*mix(.82,1.,smoothstep(0.,.5,vW.y)));
#ifdef TOGETHER
  if(m<2){ vec3 k=vec3(.3,.55,.15); c*=mix(vec3(${SHADE.map((v) => v.toFixed(2)).join(',')}),vec3(1.),smoothstep(.2,.55,dot(c,k)/max(dot(al,k)*dot(uSunCol*.9+uSkyCol,k),1e-5))); }
#endif
  c+=al*vec3(1.,.72,.45)*vFL.y*uLamps*1.1; if(m==17) c+=(r.x>0.?vec3(1.,.95,.85)*2.4:vec3(1.,.05,.02)*1.6)*uLamps;
  gl_FragColor=vec4(fog(c,vW,cameraPosition),1.);
  if(uWire>.5) gl_FragColor.rgb=uWire>1.5?vec3(.05):c;
}`;
