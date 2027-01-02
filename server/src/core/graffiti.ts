import { readPieces, type Walls } from '../../../shared/graffiti.ts';

/** The graffiti of a city, asked of the wiki: WIKI_URL is where this server reaches it, WIKI_PUBLIC_URL where a visitor does. Without WIKI_URL the walls are
 *  bare and there is nowhere to paint. It is what everybody may see; what waits for votes is on the wiki alone. */
const bare = (u: string) => { const x = new URL(u); if (!/^https?:$/.test(x.protocol)) throw new Error(`not a web address: ${u}`); return x.href.replace(/\/$/, ''); };
export class GraffitiSource {
  private at: string | null; private shown: string | null; private last: Walls; private asked = 0; private asking: Promise<Walls> | null = null;
  constructor(private city: string, at: string | undefined, shown: string | undefined, private get: typeof fetch = fetch, private every = 60_000) { this.at = at ? bare(at) : null; this.shown = this.at && bare(shown || at!); this.last = { wiki: this.shown, pieces: [] }; }
  /** The walls, at most a minute old. While the wiki does not answer they are as they were. */
  async walls(now = Date.now()): Promise<Walls> {
    if (!this.at || now - this.asked < this.every) return this.asking ?? this.last; this.asked = now;
    return (this.asking = (async () => {
      try { const r = await this.get(`${this.at}/api/${this.city}/graffiti`, { signal: AbortSignal.timeout(6000), redirect: 'error' }); if (r.ok) this.last = { wiki: this.shown, pieces: readPieces(await r.json()) }; else throw new Error(`the wiki answered ${r.status}`); }
      catch (e) { console.warn('graffiti:', (e as Error).message); } finally { this.asking = null; }
      return this.last;
    })());
  }
}
