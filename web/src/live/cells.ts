/** Which marks the map draws where several stand close (`World.put`): in each 6 m cell, one mark to a layer besides the
 *  selected one's, the marks of different layers stacked one above another. A sensor that counts (`basis` observed) takes
 *  its layer's mark in a cell from one that does not, such as a count line shown as its usual, in whichever order they
 *  come; among equals the first keeps it. */
export class Cells {
  private n = new Map<string, number>();
  private held = new Map<string, { id: string; lift: number; observed: boolean }>();
  /** The lift of a new mark and the id of a mark it displaces, or null where it gets none. */
  place(id: string, x: number, z: number, layer: string, observed: boolean, selected: string | null): { lift: number; drop?: string } | null {
    const k = `${Math.round(x / 6)},${Math.round(z / 6)}`, lk = k + layer, n = this.n.get(k) ?? 0, h = this.held.get(lk);
    if (h && id !== selected) {
      if (!observed || h.observed) return null;
      // the selected mark is drawn whatever holds the cell, so one that counts is drawn beside it rather than in its place
      if (h.id !== selected) { this.held.set(lk, { id, lift: h.lift, observed }); return { lift: h.lift, drop: h.id }; }
    }
    const lift = 1 + n * 0.9;
    this.n.set(k, n + 1);
    if (!h || id !== selected) this.held.set(lk, { id, lift, observed });
    return { lift };
  }
}
