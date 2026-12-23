import { describe, expect, it } from 'vitest';
import * as THREE from 'three';
import { Bodies } from '../web/src/live/hit.ts';

const hull = () => new THREE.BoxGeometry(8, 8, 30).translate(0, 4, 0);
const drawn = (x: number, z: number, hd: number, s = 1) => new THREE.Matrix4().compose(new THREE.Vector3(x, 0, z), new THREE.Quaternion().setFromEuler(new THREE.Euler(0, (-hd * Math.PI) / 180, 0)), new THREE.Vector3(s, s, s));
const down = (x: number, z: number) => new THREE.Ray(new THREE.Vector3(x, 100, z), new THREE.Vector3(0, -1, 0));

describe('a click on a vehicle', () => {
  it('finds a ferry from bow to stern, the way it is heading, and not beside it', () => {
    const b = new Bodies<string>(); b.add('ferry', hull(), drawn(500, 200, 90, 2), false);
    for (const dx of [-28, 0, 28]) expect(b.hit(down(500 + dx, 200), false)?.of).toBe('ferry');
    expect(b.hit(down(500, 200), false)!.dist).toBeCloseTo(84);
    expect(b.hit(down(533, 200), false)).toBeNull(); expect(b.hit(down(500, 212), false)).toBeNull();
  });
  it('takes the nearer of two, tells those underground apart, and forgets the last frame', () => {
    const b = new Bodies<string>(), g = hull(), high = drawn(0, 0, 0); high.setPosition(0, 50, 0);
    b.add('low', g, drawn(0, 0, 0), false); b.add('high', g, high, false); b.add('metro', g, high, true);
    expect(b.hit(down(0, 0), false)?.of).toBe('high'); expect(b.hit(down(0, 0), true)?.of).toBe('metro');
    b.clear(); expect(b.hit(down(0, 0), false)).toBeNull(); b.add('low', g, drawn(0, 0, 0), false); expect(b.hit(down(0, 0), false)?.of).toBe('low');
  });
  it('finds nothing in one still fading in at no size', () => { const b = new Bodies<string>(); b.add('x', hull(), drawn(0, 0, 0, 0), false); expect(b.hit(down(0, 0), false)).toBeNull(); });
});
