/**
 * Graffiti the wiki keeps (a project of its own, allthethings-wiki: src/graffiti.ts there), as the map draws it. A piece is a place on a wall
 * and the strokes of paint on it, in millimetres right and up from its lower left corner as someone facing the wall has it.
 */
export interface Stroke { c: string; w: number; k: 'spray' | 'brush'; p: number[] }
/** lon, lat and foot (metres above the sea) are the middle of its foot; faces is the bearing its wall looks along; w and h are metres. */
export interface Art { lon: number; lat: number; foot: number; faces: number; w: number; h: number; strokes: Stroke[] }
export interface Piece { id: string; title: string | null; artist: string | null; by: string; t: number; /** made for the map, or drawn from the wall in the street, or from a record */ known: 'made' | 'seen' | 'record'; art: Art }
/** What the city's server answers. `wiki` is the wiki's address for a visitor, where one may paint; null where there is no wiki. */
export interface Walls { wiki: string | null; pieces: Piece[] }

/** The most the map takes: of pieces, and of points in all. */
export const MOST = { pieces: 2000, points: 400000 };
const text = (v: unknown, max: number) => (typeof v === 'string' && v.trim() ? v.trim().slice(0, max) : null), within = (v: unknown, a: number, b: number): v is number => typeof v === 'number' && v >= a && v <= b;
/** The wiki's answer, held to the shape the map draws, whatever came: a piece with anything wrong in it is left out. */
export function readPieces(v: any): Piece[] {
  const out: Piece[] = []; let points = 0;
  for (const g of Array.isArray(v?.graffiti) ? v.graffiti.slice(-MOST.pieces) : []) {
    const a = g?.art; if (typeof g?.id !== 'string' || !/^g-[0-9a-f]{12}$/.test(g.id) || !a || !within(a.lon, -180, 180) || !within(a.lat, -90, 90) || !within(a.foot, -50, 1500) || !within(a.faces, 0, 360) || !within(a.w, 0.3, 12) || !within(a.h, 0.3, 8) || !Array.isArray(a.strokes) || a.strokes.length > 400) continue;
    const strokes: Stroke[] = []; let n = 0; for (const s of a.strokes) { if (typeof s?.c !== 'string' || !/^#[0-9a-f]{6}$/.test(s.c) || !within(s.w, 1, 1000) || !Array.isArray(s.p) || s.p.length < 2 || s.p.length % 2 || !s.p.every((x: unknown) => within(x, -1000, 13000))) continue; n += s.p.length / 2; strokes.push({ c: s.c, w: s.w, k: s.k === 'brush' ? 'brush' : 'spray', p: s.p }); }
    if (!strokes.length || n > 4000 || (points += n) > MOST.points) continue;
    out.push({ id: g.id, title: text(g.title, 120), artist: text(g.artist, 120), by: text(g.by, 60) ?? '', t: within(g.t, 0, 1e14) ? g.t : 0, known: g.known === 'seen' || g.known === 'record' ? g.known : 'made', art: { lon: a.lon, lat: a.lat, foot: a.foot, faces: a.faces, w: a.w, h: a.h, strokes } });
  }
  return out;
}
/** Where the wall's own axes point on the map (x east, z south): out of it, and to the right of someone facing it. */
export function axes(faces: number): { out: [number, number]; right: [number, number] } { const t = (faces * Math.PI) / 180, x = Math.sin(t), z = -Math.cos(t); return { out: [x, z], right: [z, -x] }; }
/** The address of the wiki's page for painting this stretch of wall. */
export function paintAt(wiki: string, city: string, a: Omit<Art, 'strokes'>): string { return `${wiki}/${city}/graffiti/new?at=${a.lon.toFixed(7)},${a.lat.toFixed(7)},${a.foot.toFixed(2)},${a.faces.toFixed(1)}&size=${a.w},${a.h}`; }
