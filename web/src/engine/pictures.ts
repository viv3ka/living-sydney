import * as THREE from 'three';
import { U } from './env.ts';
import ROWS from './pictures.json';

/** A face that wears a picture (tools/bake/pictures.py): its middle, east and north, and its foot in metres on the map; its width and height; the picture's
 *  place on the sheet in pixels (x, y, width, height); whether it repeats upward; the metres its relief stands; and,
 *  when it is worn twice, how far either side of the middle it begins, turned over on the left. */
export type Row = [number, number, number, number, number, number, number, number, number, number, number, number];
/** The sheet's width and the height of its upper half, which has the colours; the lower half has the heights. */
export const SHEET = [2048, 1536];
export const rowsOf = (city: string): Row[] => ((ROWS as unknown as Record<string, Row[]>)[city] ?? []);

/** The rows as a texture the shader reads, three texels each: the face's middle east and south, its foot, its width; its height, whether it repeats, its relief, its fold; its place on the sheet. */
export function rowTexels(rows: Row[]): Float32Array {
  const t = new Float32Array(Math.max(1, rows.length) * 12);
  rows.forEach(([x, n, y, w, h, px, py, pw, ph, rep, rel, fold], i) => t.set([x, -n, y, w, h, rep, rel, fold, px / SHEET[0], py / SHEET[1] / 2, pw / SHEET[0], ph / SHEET[1] / 2], i * 12));
  return t;
}
/** Fetches the city's sheet, when it has one; until it comes the faces that wear it are a plain grey blue. */
export function loadPictures(city: string, sharp: number): void {
  const rows = rowsOf(city), at = new THREE.DataTexture(rowTexels([]), 3, 1, THREE.RGBAFormat, THREE.FloatType); at.needsUpdate = true; U.uPictureAt.value = at; U.uPicture.value = null;
  if (!rows.length) return;
  new THREE.TextureLoader().load(`pictures/${city}.webp`, (t) => {
    t.colorSpace = THREE.SRGBColorSpace; t.flipY = false; t.generateMipmaps = true; t.minFilter = THREE.LinearMipmapLinearFilter; t.magFilter = THREE.LinearFilter; t.anisotropy = sharp;
    const r = new THREE.DataTexture(rowTexels(rows), 3, rows.length, THREE.RGBAFormat, THREE.FloatType); r.needsUpdate = true; U.uPicture.value = t; U.uPictureAt.value = r; at.dispose();
  }, undefined, () => console.warn('the landmarks’ pictures did not come'));
}
