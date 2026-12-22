import * as THREE from 'three';

/**
 * The selected thing, drawn a second time on its own into a mask (post.ts), from which the picture inks an outline round it
 * by day and lights a glow about it by night. Each kind of thing has a mask material with its own vertex shader, so that it
 * stands exactly where it was drawn, and a fragment that keeps only the selected one and writes its whole shape, whatever
 * stands in front of it, with how near it is. The outline goes round the whole shape, at the shape's depth, and the picture
 * hides it wherever the scene is nearer than that: where the thing is hidden, so is its outline.
 */
export const SU = {
  uSelClip: { value: new THREE.Vector2(1, 2) },
  /** a tree: its foot's x and z, and how near another's must be to be taken for it */
  uSelAt: { value: new THREE.Vector3(0, 0, 0.25) },
  /** a building: its box (x0, z0, x1, z1) */
  uSelBox: { value: new THREE.Vector4() },
  /** a building: its chance and height bytes as drawn (buildings.ts), and how many of them must match: 0 both, 1 the height, 2 neither */
  uSelAttr: { value: new THREE.Vector3(0, 0, 2) },
};

/** GLSL: write the mask for a fragment of the selected thing: that it is there, and how near (64 over its distance in metres,
 *  so that the nearest wins); `always` for one drawn over everything else (a train in the underground view), which nothing hides. */
export const SEL_FRAG = /* glsl */ `
uniform vec2 uSelClip;
float selLz(float z){ return uSelClip.x*uSelClip.y/(uSelClip.y-z*(uSelClip.y-uSelClip.x)); }
void selOut(bool always){ gl_FragColor=vec4(1.,always?6e4:64./selLz(gl_FragCoord.z),0.,1.); }`;

/** GLSL: in a vertex shader, after gl_Position is set, throw away a vertex of anything but the selected thing. */
export const SEL_DROP = 'gl_Position=vec4(0.,0.,2.,1.);';

/** A mask material: each pixel keeps the greatest value written there, so the nearest fragment of the thing gives its depth. */
export function maskMaterial(p: THREE.ShaderMaterialParameters): THREE.ShaderMaterial {
  return new THREE.ShaderMaterial({ ...p, uniforms: { ...p.uniforms, ...SU }, blending: THREE.CustomBlending, blendEquation: THREE.MaxEquation, blendSrc: THREE.OneFactor, blendDst: THREE.OneFactor, depthTest: false, depthWrite: false });
}

/** Append `extra` to a vertex shader that ends with `end`, inside its main(); a shader changed underneath gives no mask rather than a broken one. */
export function appendToMain(src: string, end: string, extra: string): string {
  const i = src.lastIndexOf(end); if (i < 0) { console.warn('selection mask: shader not as expected'); return src.slice(0, src.lastIndexOf('}')) + SEL_DROP + '}'; }
  return src.slice(0, i + end.length - 1) + extra + src.slice(i + end.length - 1);
}

/** What the mask draws this frame: each object with the material that keeps only the selected thing in it. */
export type MaskList = [THREE.Object3D, THREE.Material][];
