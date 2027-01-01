import * as THREE from 'three';
import { COMMON_FRAG, COMMON_VERT, FAR_MASK, U } from './env.ts';
import { SEL_FRAG, maskMaterial } from './select.ts';
import { GLASS_FRAG } from './glass.ts';
import { TALL_VERT } from './tall.ts';
import { ERA_HEAD, ERA_U, ERA_VERT, SPAN_FRAG } from './era.ts';
import { KEPT_FRAG, SINK, SINK_VERT, SUNK } from './focus.ts';

const VERT = COMMON_VERT + ERA_HEAD + SINK_VERT + /* glsl */ `
attribute vec4 pos4; attribute vec4 attr; varying vec3 vW; varying vec3 vP; varying float vH; varying vec4 vA; varying vec2 vL; uniform float uFine;
void main(){ vec3 p=pos4.xyz; vH=pos4.w*4095.875; vA=floor(attr*255.+.5);
  // a painted piece's last number is its height in metres and, for each axis, how many sixty-fourths it lies from its sixteenth (tools/bake/fine.py)
  if(uFine>.5&&vA.w>14.5&&vA.w<21.5){ float k=floor(pos4.w*32767.+.5); vH=floor(k/64.); k-=vH*64.; p+=(vec3(mod(k,4.),mod(floor(k/4.),4.),floor(k/16.))-2.)/131068.; }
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
varying vec3 vW; varying vec3 vP; varying float vH; varying vec4 vA; varying vec2 vL; uniform float uMode,uMaskLo; uniform vec4 uGala;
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
  // Paint: a piece of a hand-built landmark that carries its own colour where a building's style, chance and height are
  // (tools/bake/bake.py packs it; tools/bake/cities/painted.py makes such pieces). Tint 15 is floodlit at night; 16 is lit
  // itself, as bulbs, neon and glowing eyes are; 17 stands in the dark; 18 is window glass; 19 is
  // clear glass, which near tiles draw see-through (clearMaterial) and a far one as a window; 20 is white steel by day that coloured
  // light washes at night, to its top; 21 is pale concrete under such a light, its walls only. It is drawn here and leaves: nothing below is touched,
  // because the lit windows hang on the last bit of a building's numbers, and a compiler given other code around them rounds
  // them otherwise.
  if(vA.w>14.5&&vA.w<21.5){
    bool beam=vA.w>19.5, stone=vA.w>20.5, pane=vA.w>17.5&&!beam; vec3 hue=floor(vA.xyz+.5)/255., own=stone?vec3(.51,.427,.322):beam?vec3(1.):hue, pe=hue*uLamps*(pane?0.:stone?1.-smoothstep(.3,.6,N.y):beam?mix(1.,.6,smoothstep(40.,170.,vH)):vA.w>16.5?.04:vA.w>15.5?1.:mix(.16,.05,smoothstep(.3,.6,N.y))*mix(1.,.06,smoothstep(6.,38.,vH)));   // floodlights stand at the foot and are aimed at walls: a roof gets their spill, a tower's top next to nothing
    if(PLAIN>0.) own=mix(own,N.y>.32?vec3(.80,.78,.73):vec3(.72,.70,.65),PLAIN);
    float ps=uSnow*smoothstep(.45,.8,N.y)*.3; own=mix(own,vec3(.88,.90,.94),ps); own*=1.-.2*uWet*(1.-ps);
    vec3 pc=lit(own,N,vW,1.)*(pane?1.:mix(1.,beam?.15:.8,uLamps))+pe*1.15;
    // 18 is a window: the sky in its glass by day; at night a lamp behind most panes, each pane its own
    if(pane){ vec3 R=reflect(-V,N); float fr=.08+.8*pow(1.-max(dot(N,V),0.),4.); pc=mix(pc,sky(vec3(R.x,max(R.y,.02),R.z)),fr*.6*(1.-PLAIN));
      float face=floor(atan(N.x,-N.z)*FACES+.5), th=face/FACES, u=dot(vP.xz,vec2(cos(th),sin(th))); vec3 s=storeys(vA.xyz);
      if(s.x>0.&&N.y>.7) pc+=lit(vec3(.4),N,vW,1.)*uLamps;   // the top of a window's ledge, not a window
      else if(s.x>0.){ float work=smoothstep(6.,8.5,uHour)*(1.-smoothstep(17.5,21.5,uHour));
        pc+=roomLight(s,dot(vP.xz,normalize(vec2(-N.z,N.x))),vP.y,-V,N,work,max(length(dFdx(vP)),length(dFdy(vP))))*uLamps*.6+own*uLamps*.03; }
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
const DEPTH_ERA = `\n#ifdef ERA\n vec4 vA=floor(attr*255.+.5); float vH=pos4.w*4095.875; if(vA.w>14.5&&vA.w<21.5) vH=floor(floor(pos4.w*32767.+.5)/64.);\n#endif\n${ERA_VERT}\n`, DEPTH_GONE = '\n#ifdef ERA\n if(up<=0.) gl_Position=vec4(0.,0.,2.,1.);\n#endif\n';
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
  if(!(vA.w>14.5&&vA.w<21.5)&&uSelAttr.z<1.5){ if(abs(vA.z-uSelAttr.y)>max(1.5,uSelAttr.y*.14)) discard; if(uSelAttr.z<.5&&abs(vA.y-uSelAttr.x)>.5) discard; }
  selOut(false); }` });
}
/** What a building's face carries at a pixel (its chance, height and tint bytes), read back once for a click, to know it by. */
export const buildingProbe = new THREE.ShaderMaterial({ uniforms: { ...U, ...ERA_U }, vertexShader: VERT, fragmentShader: 'varying vec4 vA; void main(){ gl_FragColor=vec4(vA.yzw,255.)/255.; }', side: THREE.DoubleSide });
