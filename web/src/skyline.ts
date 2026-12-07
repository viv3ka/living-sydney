/**
 * The outline a city's loading screen draws. web/skyline/<id>.svg is a drawing that opens on its own in a browser or an editor:
 * the paths inside <g id="line"> are the skyline, one landmark to a path, and <path id="sea"> is the water under it.
 * web/vite.config.ts writes both into web/index.html at build time, so the outline is on the page before anything is fetched.
 *
 * The page draws the skyline by its dash offset as the city loads. A browser starts the dash again at every M, so the strokes
 * appear together, each from its first point, and not one after another.
 */
export const VIEW_BOX = '0 0 560 150';

export function skyline(svg: string): { line: string; sea: string } {
  const paths = (part: string | undefined) => [...(part ?? '').matchAll(/\sd="([^"]+)"/g)].map((m) => m[1]!.replace(/\s+/g, ' ').trim()).join('');
  if (!svg.includes(`viewBox="${VIEW_BOX}"`)) throw new Error(`a skyline is drawn in viewBox="${VIEW_BOX}", the frame the loading screen gives it`);
  const line = paths(/<g id="line"[^>]*>([\s\S]*?)<\/g>/.exec(svg)?.[1]), sea = paths(/<path id="sea"[^>]*>/.exec(svg)?.[0]);
  if (!line || !sea) throw new Error('a skyline needs paths inside <g id="line"> and a <path id="sea">');
  return { line, sea };
}
