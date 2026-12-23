import * as THREE from 'three';
import { U } from '../engine/env.ts';

/**
 * What lies under the ground is drawn as if the ground were glass: over the land and water, and before anything that stands on
 * them (engine/tiles.ts draws the land at 0 and 1, water at 4, decks at 6, buildings at 7, trees at 8), so a building or a tree
 * in front hides it as it hides the street. It ignores depth, since the ground above it is always nearer, and so must be in
 * the opaque pass, which comes first; hence GLASS's blending, since three.js blends an opaque material only if told how.
 * The underground view (U) dims the city and draws it all over the top instead.
 */
export const GLASS: THREE.ShaderMaterialParameters = { transparent: false, depthTest: false, depthWrite: false, blending: THREE.CustomBlending, blendSrc: THREE.SrcAlphaFactor, blendDst: THREE.OneMinusSrcAlphaFactor, blendSrcAlpha: THREE.OneFactor, blendDstAlpha: THREE.OneMinusSrcAlphaFactor };
/** The order each part is drawn in, under the ground and in the underground view. */
export const UNDER = { line: [5, 38], drop: [5.1, 39], train: [5.2, 40] } as const;

/** How strongly a train's depth is marked, 0 to 1: `gap` metres of ground over its roof, none where it comes out at a portal
 *  or is drawn so much larger than life that it reaches the surface; and not from so far off that the marks would run together. */
export const depthMark = (gap: number, mpp: number) => { const s = (a: number, b: number, x: number) => { const t = Math.min(1, Math.max(0, (x - a) / (b - a))); return t * t * (3 - 2 * t); }; return s(0.5, 4, gap) * (1 - s(2, 5, mpp)); };

/** Thin lines of a set width on screen, laid down afresh each frame: a train's outline on the ground above it, and the lines
 *  that drop from there to its roof. */
export class DepthLines {
  mesh: THREE.Mesh; private g = new THREE.InstancedBufferGeometry(); private n = 0; private a: THREE.InstancedBufferAttribute; private b: THREE.InstancedBufferAttribute; private c: THREE.InstancedBufferAttribute; private px = { value: 1 };
  constructor(private cap = 6000) {
    const mk = (k: string, n: number) => { const a = new THREE.InstancedBufferAttribute(new Float32Array(cap * n), n); a.setUsage(THREE.DynamicDrawUsage); this.g.setAttribute(k, a); return a; };
    this.g.setAttribute('position', new THREE.Float32BufferAttribute([0, -1, 0, 1, -1, 0, 1, 1, 0, 0, 1, 0], 3)); this.g.setIndex([0, 1, 2, 0, 2, 3]); this.a = mk('a', 4); this.b = mk('b', 4); this.c = mk('col', 4);
    this.mesh = new THREE.Mesh(this.g, new THREE.ShaderMaterial({ ...GLASS, side: THREE.DoubleSide, uniforms: { ...U, uCss: this.px },
      vertexShader: /* glsl */ `attribute vec4 a,b,col; uniform vec2 uRes; uniform float uCss; varying vec4 vC; varying float vE,vW;
      void main(){ mat4 m=projectionMatrix*viewMatrix;  vec4 A=m*vec4(a.xyz,1.),B=m*vec4(b.xyz,1.); float n=.5;
        if(A.w<n&&B.w<n){ gl_Position=vec4(0.,0.,2.,1.); return; } if(A.w<n) A=mix(A,B,(n-A.w)/(B.w-A.w)); else if(B.w<n) B=mix(B,A,(n-B.w)/(A.w-B.w));
        vec2 d=(B.xy/B.w-A.xy/A.w)*uRes; float l=length(d); d=l>1e-4?d/l:vec2(1.,0.); vec4 P=position.x<.5?A:B; vW=col.w*uCss*.5; float w=vW+1.; vE=position.y*w;
        P.xy+=vec2(-d.y,d.x)*position.y*w*2./uRes*P.w; gl_Position=P; vC=vec4(col.rgb,position.x<.5?a.w:b.w); }`,
      fragmentShader: 'precision highp float; uniform float uLamps,uXray; varying vec4 vC; varying float vE,vW; void main(){ float k=clamp(vW+.5-abs(vE),0.,1.); gl_FragColor=vec4(vC.rgb*(1.+uLamps*.35+uXray*.6),vC.a*k); }' }));
    this.mesh.frustumCulled = false; this.mesh.visible = false;
  }
  /** a line from one point to another, each with how solid it is there, `w` CSS pixels wide */
  add(x0: number, y0: number, z0: number, a0: number, x1: number, y1: number, z1: number, a1: number, c: THREE.Color, w: number) {
    if (this.n >= this.cap) return; const i = this.n++; this.a.setXYZW(i, x0, y0, z0, a0); this.b.setXYZW(i, x1, y1, z1, a1); this.c.setXYZW(i, c.r, c.g, c.b, w);
  }
  /** `css` is how many drawn pixels make one CSS pixel */
  flush(css: number) { this.px.value = css; this.g.instanceCount = this.n; this.mesh.visible = this.n > 0; if (this.n) for (const a of [this.a, this.b, this.c]) { a.clearUpdateRanges(); a.addUpdateRange(0, this.n * a.itemSize); a.needsUpdate = true; } this.n = 0; }
}
