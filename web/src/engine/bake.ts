/** Which bake of the city the page draws: the city's own, served at city/, or an alternative bake of it that geowiki records
 *  make (docs/geowiki-tool/RECORDS.md), named by ?bake=<id> and served at bake/<id>/city/: the tiles the records changed,
 *  and the city's own for everything else. */
const asked = new URLSearchParams(location.search).get('bake');
export const BAKE = asked && /^[0-9a-f]{10}$/.test(asked) ? asked : null;
export const CITY_DIR = BAKE ? `bake/${BAKE}/city/` : 'city/';
