import * as THREE from 'three';

const inv = new THREE.Matrix4(), local = new THREE.Ray(), at = new THREE.Vector3();
/** How far along a ray it meets a model's box, drawn by the matrix m: Infinity if it misses it. */
export function boxHit(ray: THREE.Ray, m: THREE.Matrix4, box: THREE.Box3): number {
  if (!m.determinant()) return Infinity;   // still fading in, at no size
  local.copy(ray).applyMatrix4(inv.copy(m).invert());
  return local.intersectBox(box, at) ? at.applyMatrix4(m).distanceTo(ray.origin) : Infinity;
}

/** What was drawn this frame, one entry a vehicle or a train's car, to be found by a click anywhere on it. */
export class Bodies<T> {
  private list: { of: T; box: THREE.Box3; ghost: boolean; m: THREE.Matrix4 }[] = []; private n = 0;
  clear() { this.n = 0; }
  add(of: T, geo: THREE.BufferGeometry, m: THREE.Matrix4, ghost: boolean) {
    if (!geo.boundingBox) geo.computeBoundingBox(); const e = (this.list[this.n++] ??= { of, box: geo.boundingBox!, ghost, m: new THREE.Matrix4() });
    e.of = of; e.box = geo.boundingBox!; e.ghost = ghost; e.m.copy(m);
  }
  /** The nearest along a ray, and how far: of those above ground, or of those under it (ghost). */
  hit(ray: THREE.Ray, ghost: boolean): { of: T; dist: number } | null {
    let of: T | null = null, dist = Infinity;
    for (let i = 0; i < this.n; i++) { const e = this.list[i]; if (e.ghost !== ghost) continue; const d = boxHit(ray, e.m, e.box); if (d < dist) { dist = d; of = e.of; } }
    return of && { of, dist };
  }
}
