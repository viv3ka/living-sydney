import * as THREE from 'three';
import { FXAAShader } from 'three/examples/jsm/shaders/FXAAShader.js';
import type { EdgeLook } from './modes.ts';
import { SU } from './select.ts';
import { flag } from './flags.ts';
import { EASU, RCAS } from './fsr.ts';

const VS = 'varying vec2 vUv; void main(){ vUv=uv; gl_Position=vec4(position.xy,0.,1.); }';

/**
 * A full-screen pass with nothing about it: the pass's own program, its uniforms where they have changed, its textures and two
 * triangles over the target. They are the two of three's PlaneGeometry, because a single larger triangle interpolates vUv a
 * hair differently, which moves about one pixel in a hundred by a level or two (`one` draws that, to compare). It takes the same materials as three's renderer does and puts GL in the same state for them, through
 * three's own state cache, so the two can be mixed; what it leaves out is the scene, the camera, the render list and the
 * matrices, which such a pass has no use for. Should a program not link, every pass goes back to three.
 */
class Cover {
  private gl: WebGL2RenderingContext; private vao: WebGLVertexArrayObject; private progs = new Map<THREE.ShaderMaterial, { p: WebGLProgram; u: [string, WebGLUniformLocation, number, number, Float32Array][] | null }>();
  constructor(private r: THREE.WebGLRenderer) {
    const gl = (this.gl = r.getContext() as WebGL2RenderingContext); this.vao = gl.createVertexArray()!; const b = gl.createBuffer(); gl.bindVertexArray(this.vao); gl.bindBuffer(gl.ARRAY_BUFFER, b); gl.bufferData(gl.ARRAY_BUFFER, new Float32Array([-1, 1, -1, -1, 1, 1, -1, -1, 1, -1, 1, 1, -1, -1, 3, -1, -1, 3]), gl.STATIC_DRAW); gl.enableVertexAttribArray(0); gl.vertexAttribPointer(0, 2, gl.FLOAT, false, 0, 0); gl.bindVertexArray(null); gl.bindBuffer(gl.ARRAY_BUFFER, null);
  }
  /** Start a pass's program compiling; nothing waits for it until it is first drawn. */
  prepare(m: THREE.ShaderMaterial) {
    const gl = this.gl, p = gl.createProgram()!, prec = ['float', 'int', 'sampler2D'].map((t) => `precision highp ${t};`).join('');
    for (const [type, src] of [[gl.VERTEX_SHADER, '#version 300 es\nlayout(location=0) in vec2 at; out vec2 vUv; void main(){ vUv=at*.5+.5; gl_Position=vec4(at,0.,1.); }'], [gl.FRAGMENT_SHADER, `#version 300 es\n#define varying in\n${prec}\nlayout(location=0) out highp vec4 pc_fragColor;\n#define gl_FragColor pc_fragColor\n#define texture2D texture\n${m.fragmentShader}`]] as const) { const sh = gl.createShader(type)!; gl.shaderSource(sh, src); gl.compileShader(sh); gl.attachShader(p, sh); gl.deleteShader(sh); }
    gl.linkProgram(p); const e = { p, u: null }; this.progs.set(m, e); return e as { p: WebGLProgram; u: [string, WebGLUniformLocation, number, number, Float32Array][] | null };
  }
  /** Draw `m` over the bound target. False if its program is no good, and then nothing was drawn. */
  draw(m: THREE.ShaderMaterial, one: boolean): boolean {
    const gl = this.gl, st = this.r.state, e = this.progs.get(m) ?? this.prepare(m);
    if (!e.u) {
      if (!gl.getProgramParameter(e.p, gl.LINK_STATUS)) return false; st.useProgram(e.p); e.u = []; let unit = 0;
      for (let i = 0, n = gl.getProgramParameter(e.p, gl.ACTIVE_UNIFORMS); i < n; i++) { const a = gl.getActiveUniform(e.p, i)!, at = gl.getUniformLocation(e.p, a.name)!, tex = a.type === gl.SAMPLER_2D; if (tex) gl.uniform1i(at, unit); e.u.push([a.name, at, a.type, tex ? unit++ : 0, new Float32Array(16).fill(NaN)]); }
    }
    st.useProgram(e.p); st.setMaterial(m, false, 0);
    for (const [name, at, type, unit, was] of e.u) {
      const v = m.uniforms[name].value;
      if (type === gl.SAMPLER_2D) st.bindTexture(gl.TEXTURE_2D, v ? (this.r.properties.get(v) as any).__webglTexture : undefined, gl.TEXTURE0 + unit);
      else if (type === gl.FLOAT) { const x = Math.fround(v); if (x !== was[0]) { was[0] = x; gl.uniform1f(at, x); } }
      else if (type === gl.FLOAT_VEC2) { const x = Math.fround(v.x), y = Math.fround(v.y); if (x !== was[0] || y !== was[1]) { was[0] = x; was[1] = y; gl.uniform2f(at, x, y); } }
      else if (type === gl.FLOAT_VEC3) gl.uniform3f(at, v.x, v.y, v.z);
      else if (type === gl.FLOAT_MAT4) gl.uniformMatrix4fv(at, false, v.elements);
      else return false;
    }
    // three keeps its own note of the vertex array bound: left at none, the mesh it drew last, if it is also the next, would be drawn without its index
    const was = gl.getParameter(gl.VERTEX_ARRAY_BINDING); gl.bindVertexArray(this.vao); one ? gl.drawArrays(gl.TRIANGLES, 6, 3) : gl.drawArrays(gl.TRIANGLES, 0, 6); gl.bindVertexArray(was); this.r.info.update(one ? 3 : 6, gl.TRIANGLES, 1); return true;
  }
}

/**
 * HDR pipeline. The scene renders at an internal resolution; grading happens there; a final pass resamples to the
 * display's full resolution with contrast-adaptive sharpening, so a large window costs sharpness gracefully instead of detail.
 *
 *   scene (HDR, MSAA) → AO → [selection mask → its blurs] → bloom pyramid → grade (AO, focus, bloom, glow, AgX, ink) → [edges] → [FXAA] → sharpen + upscale → canvas
 *
 * The selection stage runs only while something is selected (select.ts). The selected thing's whole shape is drawn alone into
 * a mask with how near it is, and blurred twice at lower resolution: narrowly, for a band about its outline, and widely, for a
 * halo; each blur carries the nearest depth of the thing about it. By day the band is inked black over the finished picture,
 * as a graphic novel outlines what it means you to look at; by night the halo and the band are added as light before the tone
 * curve, so the thing glows. Either stands at the thing's depth and is hidden where the scene is nearer. A building or a tree is
 * also made stronger in colour, and no lighter, where the mask says it is what the picture shows; a vehicle's own shader does
 * that to its paint (live/models.ts). By night whatever is selected is made brighter there too.
 *
 * The edge stage belongs to a display mode. Its shader and target are made the first time a mode asks for it.
 */
export class Post {
  private quad = new THREE.Mesh(new THREE.PlaneGeometry(2, 2)); private scene = new THREE.Scene(); private cam = new THREE.OrthographicCamera(-1, 1, 1, -1, 0, 1);
  rt!: THREE.WebGLRenderTarget; refl!: THREE.WebGLRenderTarget; private ao!: THREE.WebGLRenderTarget; private ao2!: THREE.WebGLRenderTarget; private ldr!: THREE.WebGLRenderTarget;
  private mips: THREE.WebGLRenderTarget[] = []; private ups: THREE.WebGLRenderTarget[] = [];
  /** edge stage: the look to draw, how far it is faded in (0..1), and whether it had to be abandoned */
  edges: EdgeLook | null = null; edgeK = 0; edgeFailed = false; private mEdge: THREE.ShaderMaterial | null = null; private ldr2: THREE.WebGLRenderTarget | null = null;
  /** selection stage: how far it is faded in (0 while nothing is selected), and CSS pixels to internal ones */
  sel = 0; css = 1; private sm: THREE.WebGLRenderTarget | null = null; private sh: THREE.WebGLRenderTarget[] = []; private sq: THREE.WebGLRenderTarget[] = []; private selOn = false;
  /** volumetric clouds (clouds/clouds.ts), added into the HDR picture after the scene and before AO, bloom and the grade */
  clouds: { draw(cam: THREE.PerspectiveCamera, rt: THREE.WebGLRenderTarget): boolean } | null = null;
  /** the sea risen over the city (flood.ts): draws the scene itself, and gives back the target that then holds the picture */
  flood: { on: boolean; draw(r: THREE.WebGLRenderer, scene: THREE.Scene, cam: THREE.PerspectiveCamera, from: THREE.WebGLRenderTarget): THREE.WebGLRenderTarget } | null = null;
  aoOn = true; bloomOn = true; reflOn = true; dof = 1; dofMax = 1; samples = 4; sharp = 0.5; w = 1; h = 1; ow = 1; oh = 1;

  aoTaps = Math.min(16, Math.max(2, Math.round(flag<number>('aoTaps', 10, 'depths looked at about each point for ambient occlusion, 2 to 16'))));
  aoRes: number = flag<number>('aoRes', 2, 'ambient occlusion traced at the picture’s size divided by 2 or 4; at 4, spread to half size again along depth') >= 3 ? 4 : 2;
  fxaa: boolean = flag<boolean>('fxaa', false, 'edges smoothed in the finished picture (FXAA); with msaa:0, in place of multisampling');
  private aa: THREE.WebGLRenderTarget | null = null; private mFxaa = this.mat(FXAAShader.fragmentShader, { tDiffuse: null, resolution: new THREE.Vector2() });
  fsr: boolean = flag<boolean>('fsr', false, 'the picture enlarged along its edges and then sharpened at full size (AMD FSR 1), in place of one pass that does both');
  private easu: THREE.WebGLRenderTarget | null = null; private mEasu = this.mat(EASU, { t: null, from: new THREE.Vector2(), to: new THREE.Vector2() }); private mRcas = this.mat(RCAS, { t: null, con: 2 ** -0.2 });
  smallFloat = Math.min(2, Math.max(0, Math.round(flag<number>('smallFloat', 0, 'light kept in 4 bytes a pixel, not 8 (R11F_G11F_B10F): 1 for the glow, 2 for the scene as well; volumetric clouds need the scene’s alpha and keep it'))));
  private mDown = this.mat(/* glsl */ `uniform sampler2D t; uniform vec2 px; uniform float first; varying vec2 vUv;
    void main(){ vec3 c=vec3(0.); float w=0.;
      for(int x=-1;x<=1;x++) for(int y=-1;y<=1;y++){ vec3 s=texture2D(t,vUv+vec2(x,y)*px).rgb; float k=(x==0?2.:1.)*(y==0?2.:1.);
        if(first>.5){ s=min(s,vec3(16.)); k/=1.+dot(s,vec3(.3)); } c+=s*k; w+=k; }
      gl_FragColor=vec4(c/w,1.); }`, { t: null, px: new THREE.Vector2(), first: 0 });
  private mUp = this.mat(/* glsl */ `uniform sampler2D t,b; uniform vec2 px; varying vec2 vUv;
    void main(){ vec3 c=vec3(0.); float w=0.; for(int x=-1;x<=1;x++) for(int y=-1;y<=1;y++){ float k=(x==0?2.:1.)*(y==0?2.:1.); c+=texture2D(t,vUv+vec2(x,y)*px).rgb*k; w+=k; }
      gl_FragColor=vec4(texture2D(b,vUv).rgb+c/w,1.); }`, { t: null, b: null, px: new THREE.Vector2() });
  private mAo = this.mat(/* glsl */ `
    #define AO_TAPS ${this.aoTaps}
    precision highp float; uniform highp sampler2D d; uniform vec2 px; uniform mat4 ip; uniform float rad; varying vec2 vUv;
    vec3 vp(vec2 u){ u=(floor(u/px+.25)+.5)*px; float z=texture2D(d,u).r; vec4 p=ip*vec4(vec3(u,z)*2.-1.,1.); return p.xyz/p.w; }
    void main(){ float z=texture2D(d,vUv).r; if(z>=.99999){ gl_FragColor=vec4(1.); return; }
      vec3 P=vp(vUv), r=vp(vUv+vec2(px.x,0.))-P, l=P-vp(vUv-vec2(px.x,0.)), u=vp(vUv+vec2(0.,px.y))-P, b=P-vp(vUv-vec2(0.,px.y));
      vec3 N=normalize(cross(abs(r.z)<abs(l.z)?r:l, abs(u.z)<abs(b.z)?u:b));
      float a=fract(52.9829*fract(dot(gl_FragCoord.xy,vec2(.06711056,.00583715))))*6.283, occ=0., sr=clamp(rad/(-P.z)*.9/px.y,3.,64.);
      for(int i=0;i<AO_TAPS;i++){ float t=(float(i)+.5)/float(AO_TAPS), an=a+float(i)*2.39996; vec3 v=vp(vUv+vec2(cos(an),sin(an))*sr*sqrt(t)*px)-P; float L=length(v);
        occ+=max(0.,dot(N,v/max(L,1e-3))-.07)*smoothstep(1.,0.,L/(rad*2.4)); }
      gl_FragColor=vec4(vec3(clamp(1.-occ/float(AO_TAPS)*2.6,0.,1.)),1.); }`, { d: null, px: new THREE.Vector2(), ip: new THREE.Matrix4(), rad: 20 });
  private mBlur = this.mat(/* glsl */ `uniform sampler2D t; uniform highp sampler2D d; uniform vec2 px; uniform float near,far; varying vec2 vUv;
    float lz(float z){ return near*far/(far-z*(far-near)); }
    void main(){ float c=0.,w=0.,z0=lz(texture2D(d,vUv+px*.12).r);
      for(int x=-2;x<=1;x++) for(int y=-2;y<=1;y++){ vec2 u=vUv+(vec2(x,y)+.5)*px; float k=exp(-abs(lz(texture2D(d,u+px*.12).r)-z0)/(z0*.006)); c+=texture2D(t,u).r*k; w+=k; }
      gl_FragColor=vec4(vec3(c/max(w,1e-4)),1.); }`, { t: null, d: null, px: new THREE.Vector2(), near: 1, far: 2 });
  /** in place of mBlur where the occlusion was traced at a quarter: the sixteen traced points about this one, by nearness and by
   *  how close their depth is to its own; the small constant keeps a point none of them matches from going dark */
  private mSpread = this.mat(/* glsl */ `uniform sampler2D t; uniform highp sampler2D d; uniform vec2 ap,px; uniform float near,far; varying vec2 vUv;
    float lz(float z){ return near*far/(far-z*(far-near)); }
    void main(){ float c=0.,w=0.,z0=lz(texture2D(d,vUv+px*.24).r); vec2 g=vUv/ap-.5, b=floor(g), f=g-b;
      for(int x=-1;x<=2;x++) for(int y=-1;y<=2;y++){ vec2 at=vec2(x,y), u=(b+at+.5)*ap, n=1.-abs(at-f)*.5; float k=n.x*n.y*(exp(-abs(lz(texture2D(d,u+px*.24).r)-z0)/(z0*.006))+1e-3); c+=texture2D(t,u).r*k; w+=k; }
      gl_FragColor=vec4(vec3(c/max(w,1e-6)),1.); }`, { t: null, d: null, ap: new THREE.Vector2(), px: new THREE.Vector2(), near: 1, far: 2 });
  private mGrade = this.mat(/* glsl */ `precision highp float; uniform sampler2D t,a,b,m1,m2,sm,sn,sw; uniform highp sampler2D d; uniform vec2 px; uniform float bloom,aoK,night,soft,dof,time,expo,near,far,foc,flash,sel,vivid,bandPx,haloPx,clouded; varying vec2 vUv;
    float lz(float z){ return near*far/(far-z*(far-near)); }
    vec3 agx(vec3 v){
      const mat3 M=mat3(.842479062253094,.0423282422610123,.0423756549057051,.0784335999999992,.878468636469772,.0784336,.0792237451477643,.0791661274605434,.879142973793104);
      const mat3 I=mat3(1.19687900512017,-.0528968517574562,-.0529716355144438,-.0980208811401368,1.15190312990417,-.0980434501171241,-.0990297440797205,-.0989611768448433,1.15107367264116);
      v=M*v; v=clamp((log2(max(v,1e-10))+12.47393)/16.5,0.,1.); vec3 x2=v*v,x4=x2*x2; v=15.5*x4*x2-40.14*x4*v+31.96*x4-6.868*x2*v+.4298*x2+.1191*v-.00232;
      // look: a firmer toe by day for clarity, a gentler one at night so the dark keeps its colour
      float l=dot(v,vec3(.2126,.7152,.0722)); v=pow(max(v,0.),vec3(mix(1.44,1.27,soft))); v=l+(v-l)*mix(1.34,1.42,night); return I*clamp(v,0.,1.); }
    void main(){ vec2 p=vUv-.5; float z=lz(texture2D(d,vUv).r); vec4 c4=texture2D(t,vUv); vec3 c=c4.rgb; float seen=mix(1.,clamp(c4.a,0.,1.),clouded); /* how much of the scene shows through marched cloud */
      float ao=mix(1.,texture2D(a,vUv).r,aoK*seen); c*=vec3(ao,ao*.985+.015,ao*.96+.04);
      float df=seen*dof*.8*smoothstep(.22,.74,abs(z-foc)/foc*1.6+abs(p.y)*.3-.10);
      if(df>.01){ vec3 bl=mix(c,texture2D(m1,vUv).rgb,smoothstep(0.,.55,df)); c=mix(bl,texture2D(m2,vUv).rgb,smoothstep(.55,1.2,df)); }
      c+=texture2D(b,vUv).rgb*bloom; c*=expo; c+=flash*vec3(.05,.055,.07);
      ${'' /* the selected thing: a band about its outline, from where the narrow blur of its mask is .62 (just inside the edge)
            out to where it is .07, so its width is set by the blur and a twig narrower than that is drawn as a stroke of it */}
      float band=0., ink=0.; if(sel>0.){ float g=smoothstep(.15,.45,night);
        if(vivid+g>0.){ vec2 sM=texture2D(sm,vUv).rg; float o=64./max(sM.g,1e-4); if(sM.r>.5&&z>o-.35-o*.004){
          ${'' /* grey and white are left as they are, or the tint of the light on them would be made stronger too;
                and so is blue by night, when the light itself is blue */}
          float hi=max(c.r,max(c.g,c.b)), own=smoothstep(.12,.4,(hi-min(c.r,min(c.g,c.b)))/max(hi,1e-5))*(1.-g*smoothstep(0.,.2,(c.b-max(c.r,c.g))/max(hi,1e-5))); c=max(mix(vec3(dot(c,vec3(.2126,.7152,.0722))),c,1.+vivid*sel*own),0.);
          ${'' /* and by night it is lit up: multiplied, so that its colour stays what it is, and by less the brighter it is
                already, or its lamps and lit windows would go to white */}
          c*=1.+2.*g*sel*.15/(.15+max(c.r,max(c.g,c.b))); } }
        vec2 sN=texture2D(sn,vUv).rg, sW=texture2D(sw,vUv).rg; float bn=sN.r, bw=sW.r, fw=max(fwidth(bn),.004), in_=smoothstep(.45,.75,bn);
        band=smoothstep(.07-fw,.07+fw,bn)*(1.-smoothstep(.62-fw,.62+fw,bn))*sel; float halo=bw*(1.-in_)*sel;
        if(band+halo+in_>0.){
          ${'' /* hidden where the scene is nearer than the thing. The ground before a thing's foot is nearer than its foot by as
                much as the ground falls away per pixel times the pixels the band reaches from the edge, so that much is let pass;
                the slope is taken on the gentler side, so that an edge in the depth does not count as one */}
          float zr=lz(texture2D(d,vUv+vec2(px.x,0.)).r), zl=lz(texture2D(d,vUv-vec2(px.x,0.)).r), zu=lz(texture2D(d,vUv+vec2(0.,px.y)).r), zd=lz(texture2D(d,vUv-vec2(0.,px.y)).r);
          float sl=max(min(abs(zr-z),abs(z-zl)),min(abs(zu-z),abs(z-zd))), oN=64./max(sN.g,1e-4), oW=64./max(sW.g,1e-4);
          float shN=step(oN-.35-oN*.004-sl*bandPx,z), shW=step(oW-.35-oW*.004-sl*haloPx,z); band*=shN; in_*=shN; halo*=shW; }
        ink=band*(1.-g);
        c+=vec3(1.,.80,.52)*(halo*.3+band*.55)*g; }
      c*=1.-dot(p*vec2(.9,1.),p*vec2(.9,1.))*.36; c=agx(c); c=mix(c,c*vec3(1.025,1.,.965)+vec3(0.,.002,.005),1.-night*.6); c=mix(c,vec3(.014,.015,.018),ink);
      float n=fract(sin(dot(gl_FragCoord.xy+fract(time)*61.,vec2(12.9898,78.233)))*43758.5453); gl_FragColor=vec4(clamp(c,0.,1.)+(n-.5)*.009,1.); }`,
    { t: null, a: null, b: null, m1: null, m2: null, sm: null, sn: null, sw: null, d: null, px: new THREE.Vector2(), bandPx: 4, haloPx: 30, bloom: 0.05, aoK: 1, night: 0, soft: 0, dof: 1, time: 0, expo: 1, near: 1, far: 2, foc: 1, flash: 0, sel: 0, vivid: 0, clouded: 0 });
  /** the selection mask's blur: one direction of a Gaussian over its shape (r), its taps spread to reach three sigmas, and
   *  the greatest nearness (g) under them, so the thing's depth reaches as far as its blur does */
  private mSelBlur = this.mat(/* glsl */ `uniform sampler2D t; uniform vec2 dir; uniform float sig; varying vec2 vUv;
    void main(){ float st=max(1.,sig*.25), s=0., w=0., m=0.; for(int i=-12;i<=12;i++){ float x=float(i)*st, k=exp(-x*x/(2.*sig*sig)); vec2 v=texture2D(t,vUv+dir*x).rg; s+=v.r*k; w+=k; m=max(m,v.g); } gl_FragColor=vec4(s/w,m,0.,1.); }`, { t: null, dir: new THREE.Vector2(), sig: 1 });
  /** the selection mask halved: the mean of each four texels' shape, and the greatest of their nearness */
  private mHalf = this.mat(/* glsl */ `uniform sampler2D t; uniform vec2 px; varying vec2 vUv;
    void main(){ vec2 a=texture2D(t,vUv-px*.5).rg, b=texture2D(t,vUv+vec2(px.x,-px.y)*.5).rg, c=texture2D(t,vUv+vec2(-px.x,px.y)*.5).rg, d=texture2D(t,vUv+px*.5).rg;
      gl_FragColor=vec4((a.r+b.r+c.r+d.r)*.25,max(max(a.g,b.g),max(c.g,d.g)),0.,1.); }`, { t: null, px: new THREE.Vector2() });
  /** Contrast-adaptive sharpening while resampling to the display. */
  private mFinal = this.mat(/* glsl */ `precision highp float; uniform sampler2D t; uniform vec2 px; uniform float sharp; varying vec2 vUv;
    void main(){ vec3 c=texture2D(t,vUv).rgb, n=texture2D(t,vUv+vec2(0.,px.y)).rgb, s=texture2D(t,vUv-vec2(0.,px.y)).rgb, e=texture2D(t,vUv+vec2(px.x,0.)).rgb, w=texture2D(t,vUv-vec2(px.x,0.)).rgb;
      vec3 mn=min(c,min(min(n,s),min(e,w))), mx=max(c,max(max(n,s),max(e,w)));
      vec3 k=sqrt(clamp(min(mn,1.-mx)/max(mx,vec3(1e-4)),0.,1.))*(-1./mix(8.,5.,sharp));
      gl_FragColor=vec4((c+(n+s+e+w)*k)/(1.+4.*k),1.); }`, { t: null, px: new THREE.Vector2(), sharp: 0.5 });

  /** the materials three.js will draw with, for building the shaders early: none where Cover draws the passes, which builds its own */
  materials() { return this.triPass ? [] : Object.values(this).filter((m): m is THREE.ShaderMaterial => m instanceof THREE.ShaderMaterial); }
  /** switches (flags.ts), here so that the measuring tools can turn each over on one page. `invalidate` is identical but no faster on an M1 Ultra; it is meant for phones, whose GPUs work in tile memory, and stays off until one has shown it helps */
  oneTri = flag('oneTri', false, 'full-screen passes cover the target with one triangle, not two; needs triPass');
  triPass: boolean = flag('triPass', true, 'full-screen passes drawn by a minimal path, not as a scene');
  bloomLevels = Math.min(6, Math.max(2, Math.round(flag<number>('bloomLevels', 6, 'how many times the picture is halved for its glow, 2 to 6; two passes each, less one'))));
  invalidate = flag('invalidate', false, 'tells the GPU which targets need not be kept or fetched back: multisampled depth once resolved, the reflection’s depth, and what a full-screen pass is about to cover');
  skipZero = flag('skipZero', true, 'bloom passes left out where their result is multiplied by zero'); keepSize = flag('keepSize', true, 'targets and canvas kept when a resize changes nothing'); private cover: Cover; private made = ''; private levels = 6;
  constructor(private r: THREE.WebGLRenderer) { this.quad.frustumCulled = false; this.scene.add(this.quad); this.cover = new Cover(r); if (this.triPass) for (const m of [this.mDown, this.mUp, this.mAo, this.aoRes > 2 ? this.mSpread : this.mBlur, this.mGrade, ...(this.fxaa ? [this.mFxaa] : []), ...(this.fsr ? [this.mEasu, this.mRcas] : [this.mFinal])]) this.cover.prepare(m); }
  private mat(fs: string, u: Record<string, any>) { return new THREE.ShaderMaterial({ vertexShader: VS, fragmentShader: fs, uniforms: Object.fromEntries(Object.entries(u).map(([k, v]) => [k, { value: v }])), depthTest: false, depthWrite: false, toneMapped: false }); }

  /** w,h: internal render size · ow,oh: canvas size */
  size(w: number, h: number, ow: number, oh: number) {
    const key = [w, h, ow, oh, this.samples, this.aoRes, this.fsr, this.smallFloat, !!this.clouds].join(); if (this.keepSize && key === this.made) return; this.made = key;
    this.w = w; this.h = h; this.ow = ow; this.oh = oh; for (const x of [this.rt, this.refl, this.ao, this.ao2, this.ldr, this.ldr2, this.aa, this.easu, ...this.mips, ...this.ups]) x?.dispose(); this.ldr2 = null; this.aa = null; this.easu = null; this.dropSel();
    const mk = (a: number, b: number, extra: any = {}) => new THREE.WebGLRenderTarget(Math.max(1, a | 0), Math.max(1, b | 0), { type: THREE.HalfFloatType, depthBuffer: false, ...extra });
    const small = this.r.extensions.has('EXT_color_buffer_float') ? { type: THREE.UnsignedInt101111Type, format: THREE.RGBFormat } : {}, glow = this.smallFloat > 0 ? small : {};
    this.rt = mk(w, h, { ...(this.smallFloat > 1 && !this.clouds ? small : {}), depthBuffer: true, samples: this.samples, storeMultisampledDepthBuffer: !this.invalidate }); this.rt.depthTexture = new THREE.DepthTexture(w, h, THREE.UnsignedIntType);
    this.refl = mk(w / 2, h / 2, { depthBuffer: true }); this.refl.texture.minFilter = this.refl.texture.magFilter = THREE.LinearFilter;
    this.ao = mk(w / this.aoRes, h / this.aoRes, { type: THREE.UnsignedByteType }); this.ao2 = mk(w / 2, h / 2, { type: THREE.UnsignedByteType }); this.ldr = mk(w, h, { type: THREE.UnsignedByteType });
    this.mips = []; this.ups = []; let a = w / 2, b = h / 2; for (let i = 0; i < 6 && a > 8 && b > 8; i++, a /= 2, b /= 2) { this.levels = i + 1; if (i >= this.bloomLevels) continue; this.mips.push(mk(a, b, glow)); this.ups.push(mk(a, b, glow)); }
  }
  private dRT: THREE.WebGLRenderTarget | null = null; private dBuf = new Float32Array(4);
  private mDepthAt = this.mat('uniform sampler2D d; uniform vec2 at; void main(){ gl_FragColor=vec4(texture2D(d,at).r); }', { d: null, at: new THREE.Vector2() });
  /** The depth (0 at the near plane, 1 at the far) the last picture has at (u, v), each 0 to 1 from the bottom left; 1 if it
   *  cannot be read. Read back from the GPU: a stall, for a pointer and not for a frame. */
  depthAt(u: number, v: number): number {
    if (!this.rt?.depthTexture) return 1; const m = this.mDepthAt.uniforms; m.d.value = this.rt.depthTexture; m.at.value.set(u, v);
    try { this.dRT ??= new THREE.WebGLRenderTarget(1, 1, { type: THREE.FloatType, depthBuffer: false }); this.pass(this.mDepthAt, this.dRT); this.r.readRenderTargetPixels(this.dRT, 0, 0, 1, 1, this.dBuf); return this.dBuf[0]; } catch { return 1; } finally { this.r.setRenderTarget(null); }
  }
  /** Give the selection stage's targets back. */
  dropSel() { for (const x of [this.sm, ...this.sh, ...this.sq]) x?.dispose(); this.sm = null; this.sh = []; this.sq = []; }
  /**
   * Draw the selected thing's mask (`mask` draws it into the target it is given) and blur it: narrowly at half resolution, for
   * an ink line about 2.6 CSS pixels wide, and widely at a quarter, for a halo about 11.
   */
  private drawSel(cam: THREE.PerspectiveCamera, mask: (to: THREE.WebGLRenderTarget) => void) {
    const mk = (d: number) => new THREE.WebGLRenderTarget(Math.max(1, Math.round(this.w / d)), Math.max(1, Math.round(this.h / d)), { type: THREE.HalfFloatType, depthBuffer: false });
    if (!this.sm) { this.sm = mk(1); this.sh = [mk(2), mk(2), mk(2)]; this.sq = [mk(4), mk(4)]; }
    SU.uSelClip.value.set(cam.near, cam.far);
    const r = this.r, col = r.getClearColor(new THREE.Color()), al = r.getClearAlpha(); r.setClearColor(0x000000, 0); r.setRenderTarget(this.sm); r.clear(); r.setClearColor(col, al); mask(this.sm);
    const h = this.mHalf.uniforms, b = this.mSelBlur.uniforms, [h0, h1, h2] = this.sh, [q0, q1] = this.sq;
    const blur = (from: THREE.WebGLRenderTarget, via: THREE.WebGLRenderTarget, to: THREE.WebGLRenderTarget, sig: number) => {
      b.sig.value = sig; b.t.value = from.texture; b.dir.value.set(1 / from.width, 0); this.pass(this.mSelBlur, via); b.t.value = via.texture; b.dir.value.set(0, 1 / from.height); this.pass(this.mSelBlur, to);
    };
    h.t.value = this.sm.texture; h.px.value.set(1 / this.sm.width, 1 / this.sm.height); this.pass(this.mHalf, h0); blur(h0, h1, h2, Math.max(0.7, (2.6 * this.css) / 1.53 / 2));
    h.t.value = h0.texture; h.px.value.set(1 / h0.width, 1 / h0.height); this.pass(this.mHalf, q0); blur(q0, q1, q0, Math.max(1, (11 * this.css) / 4));
  }
  /** Give the edge stage's target back once its mode has faded out. */
  dropEdges() { this.ldr2?.dispose(); this.ldr2 = null; }
  /** Surface edges from depth alone: a pixel is on an edge where the slope to its left and right (or above and below) disagree. */
  private drawEdges(cam: THREE.PerspectiveCamera, look: EdgeLook, time: number, dist: number) {
    const fresh = !this.mEdge;
    this.mEdge ??= this.mat(/* glsl */ `precision highp float; uniform sampler2D t; uniform highp sampler2D d; uniform vec2 px,tf; uniform vec3 line,back; uniform float near,far,foc,k,keep,time; varying vec2 vUv;
      float lz(float z){ return near*far/(far-z*(far-near)); }
      vec3 vp(vec2 u){ float z=lz(texture2D(d,u).r); return vec3((u*2.-1.)*tf*z,-z); }
      float bend(vec3 a,vec3 b){ return 1.-abs(dot(normalize(a),normalize(b))); }
      ${'' /* a fold in a surface is a weak edge, a jump in depth a strong one; the wider the view, the less the weak ones count */}
      float edge(vec2 u,vec2 o){ vec3 P=vp(u); float m=-P.z*tf.y*2.*o.y; vec3 r=vp(u+vec2(o.x,0.))-P, l=P-vp(u-vec2(o.x,0.)), a=vp(u+vec2(0.,o.y))-P, b=P-vp(u-vec2(0.,o.y));
        float weak=mix(.7,.07,smoothstep(.4,2.4,m)); return smoothstep(.012,.09,max(bend(r,l),bend(a,b)))*mix(weak,1.,smoothstep(1.5,9.,max(length(r-l),length(a-b))/m)); }
      void main(){ vec3 c=texture2D(t,vUv).rgb; float z=lz(texture2D(d,vUv).r);
        float e=edge(vUv,px), halo=edge(vUv,px*2.6);
        ${'' /* lines thin out behind the point of focus, where buildings shrink to a few pixels and everything would be an edge */}
        float reach=1.-.93*smoothstep(foc*1.05,foc*2.6,z), close=1.-smoothstep(foc*.7,foc*1.5,z), lum=dot(c,vec3(.2126,.7152,.0722));
        vec3 w=back+line*((e+halo*.3*close)*reach+pow(lum,2.)*keep); w+=vec3(.5,.18,.45)*e*reach*close*.5;
        ${'' /* fading in: rows of the picture switch over a few at a time */}
        float n=fract(sin(dot(vec2(floor(vUv.y*140.),floor(time*26.)),vec2(12.9898,78.233)))*43758.5453);
        gl_FragColor=vec4(mix(c,min(w,vec3(1.)),clamp(k*1.7-n*.7,0.,1.)),1.); }`, { t: null, d: null, px: new THREE.Vector2(), tf: new THREE.Vector2(), line: new THREE.Vector3(), back: new THREE.Vector3(), near: 1, far: 2, foc: 1, k: 0, keep: 0, time: 0 });
    this.ldr2 ??= new THREE.WebGLRenderTarget(this.w, this.h, { type: THREE.UnsignedByteType, depthBuffer: false });
    const u = this.mEdge.uniforms, th = Math.tan((cam.fov * Math.PI) / 360); u.t.value = this.ldr.texture; u.d.value = this.rt.depthTexture; u.px.value.set(1 / this.w, 1 / this.h); u.tf.value.set(th * cam.aspect, th);
    u.line.value.fromArray(look.line); u.back.value.fromArray(look.back); u.keep.value = look.keep; u.near.value = cam.near; u.far.value = cam.far; u.foc.value = dist; u.k.value = this.edgeK; u.time.value = time % 1000;
    this.pass(this.mEdge, this.ldr2);
    if (fresh) { const d = (this.r.properties.get(this.mEdge) as any)?.currentProgram?.diagnostics; if (d && !d.runnable) throw new Error('shader did not compile'); }
    return this.ldr2;
  }
  private pass(m: THREE.ShaderMaterial, to: THREE.WebGLRenderTarget | null) {
    this.r.setRenderTarget(to); if (to && this.invalidate) this.drop('COLOR_ATTACHMENT0');
    if (this.triPass) { if (this.cover.draw(m, this.oneTri)) return; console.warn('a full-screen pass did not link; back to three'); this.triPass = false; } this.quad.material = m; this.r.render(this.scene, this.cam);
  }
  /** Say that one attachment of the bound target holds nothing worth keeping. */
  drop(what: 'COLOR_ATTACHMENT0' | 'DEPTH_ATTACHMENT') { const gl = this.r.getContext() as WebGL2RenderingContext; gl.invalidateFramebuffer(gl.FRAMEBUFFER, [gl[what]]); }
  render(scene: THREE.Scene, cam: THREE.PerspectiveCamera, o: { night: number; soft: number; dist: number; /** how much of the miniature's focus there is, 0 in the street */ near?: number; time: number; expo: number; flash: number; /** how much stronger the selected thing's colour is drawn */ vivid?: number; mask?: ((to: THREE.WebGLRenderTarget) => void) | null }) {
    if (this.clouds && this.rt.texture.format === THREE.RGBFormat) this.size(this.w, this.h, this.ow, this.oh); /* clouds came on after the targets were made */
    const r = this.r; r.setRenderTarget(this.rt); r.clear(); const wet = this.flood?.on ? this.flood.draw(r, scene, cam, this.rt) : null, pic = wet ?? this.rt; if (!wet) r.render(scene, cam); const D = pic.depthTexture;
    let clouded = false; if (this.clouds) { try { clouded = this.clouds.draw(cam, pic); } catch (e) { console.warn('clouds off:', e); this.clouds = null; } }
    const selOn = this.sel > 0 && !!o.mask; if (selOn) this.drawSel(cam, o.mask!); else if (this.selOn) this.dropSel(); this.selOn = selOn;
    if (this.aoOn) {
      let u = this.mAo.uniforms; u.d.value = D; u.px.value.set(1 / this.w, 1 / this.h); u.ip.value.copy(cam.projectionMatrixInverse); u.rad.value = Math.min(90, 10 + o.dist * 0.0035); this.pass(this.mAo, this.ao);
      if (this.aoRes > 2) { u = this.mSpread.uniforms; u.t.value = this.ao.texture; u.d.value = D; u.ap.value.set(1 / this.ao.width, 1 / this.ao.height); u.px.value.set(1 / this.w, 1 / this.h); u.near.value = cam.near; u.far.value = cam.far; this.pass(this.mSpread, this.ao2); }
      else { u = this.mBlur.uniforms; u.t.value = this.ao.texture; u.d.value = D; u.px.value.set(2 / this.w, 2 / this.h); u.near.value = cam.near; u.far.value = cam.far; this.pass(this.mBlur, this.ao2); }
    }
    const bloomK = this.bloomOn ? (0.012 + 0.03 * o.night) * (this.levels / this.mips.length) : 0, /* each level adds the same light, so fewer are weighted up to add as much in all */ none = this.skipZero && bloomK === 0, downs = none ? (this.dof * this.dofMax > 0 ? 2 : 0) : this.mips.length; /* depth of field reads the first two of the bloom's levels */
    let src: THREE.WebGLRenderTarget = pic;
    this.mips.forEach((m, i) => { if (i >= downs) return; const u = this.mDown.uniforms; u.t.value = src.texture; u.px.value.set(1 / src.width, 1 / src.height); u.first.value = i === 0 ? 1 : 0; this.pass(this.mDown, m); src = m; });
    let up = this.mips[this.mips.length - 1];
    for (let i = none ? -1 : this.mips.length - 2; i >= 0; i--) { const u = this.mUp.uniforms; u.t.value = up.texture; u.b.value = this.mips[i].texture; u.px.value.set(1 / up.width, 1 / up.height); this.pass(this.mUp, this.ups[i]); up = this.ups[i]; }
    const u = this.mGrade.uniforms; u.t.value = pic.texture; u.d.value = D; u.a.value = this.ao2.texture; u.b.value = up.texture; u.m1.value = this.mips[0].texture; u.m2.value = (this.mips[1] ?? this.mips[0]).texture;
    u.bloom.value = bloomK; u.aoK.value = this.aoOn ? 1 - 0.4 * o.night : 0; u.night.value = o.night; u.soft.value = Math.max(o.night, o.soft); u.dof.value = this.dof * this.dofMax * (o.near ?? 1); u.time.value = o.time; u.expo.value = o.expo; u.near.value = cam.near; u.far.value = cam.far; u.foc.value = o.dist; u.flash.value = o.flash; u.clouded.value = clouded || wet ? 1 : 0;
    u.sel.value = selOn ? this.sel : 0; u.vivid.value = o.vivid ?? 0; u.sm.value = selOn ? this.sm!.texture : null; u.px.value.set(1 / this.w, 1 / this.h); u.bandPx.value = 2.6 * this.css + 2; u.haloPx.value = 33 * this.css; u.sn.value = selOn ? this.sh[2].texture : null; u.sw.value = selOn ? this.sq[0].texture : null;
    this.pass(this.mGrade, this.ldr);
    let out = this.ldr; if (this.edgeK > 0 && this.edges) { try { out = this.drawEdges(cam, this.edges, o.time, o.dist); } catch (e) { console.warn('edge stage off:', e); this.edges = null; this.edgeK = 0; this.edgeFailed = true; } }
    if (this.fxaa) { this.aa ??= new THREE.WebGLRenderTarget(this.w, this.h, { type: THREE.UnsignedByteType, depthBuffer: false }); const x = this.mFxaa.uniforms; x.tDiffuse.value = out.texture; x.resolution.value.set(1 / this.w, 1 / this.h); this.pass(this.mFxaa, this.aa); out = this.aa; }
    if (this.fsr) {
      if (this.ow > this.w || this.oh > this.h) { this.easu ??= new THREE.WebGLRenderTarget(this.ow, this.oh, { type: THREE.UnsignedByteType, depthBuffer: false }); const x = this.mEasu.uniforms; x.t.value = out.texture; x.from.value.set(this.w, this.h); x.to.value.set(this.ow, this.oh); this.pass(this.mEasu, this.easu); out = this.easu; }
      this.mRcas.uniforms.t.value = out.texture; this.pass(this.mRcas, null); return;
    }
    const f = this.mFinal.uniforms; f.t.value = out.texture; f.px.value.set(1 / this.w, 1 / this.h); f.sharp.value = this.sharp; this.pass(this.mFinal, null);
  }
}
