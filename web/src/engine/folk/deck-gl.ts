/** How the decks of people (deck.ts) lie in their texture, and how the shaders of marks and far sitters read a card: kept apart from the
 *  rest, for engine/people-gl.ts and engine/seats.ts are loaded with or without the modelled people. */
/** cards a deck, and across a line of the texture; texels a card; decks at most */
export const CARDS = 512, LINE = 256, COLS = 9, ROWS = 192;
/** a card's texel: `deck` and `card` whole numbers, `part` as deck.ts lists them. Its colour, and how tall they are over 2.2 m (0: not dealt yet) */
export const CARD = /* glsl */ `
uniform sampler2D uDeck;
ivec2 cardAt(int deck, int card){ return ivec2((card&${LINE - 1})*${COLS},deck*${CARDS / LINE}+card/${LINE}); }
vec4 cardOf(ivec2 c, int p){ vec4 t=texelFetch(uDeck,c+ivec2(p,0),0); return vec4(t.rgb*t.rgb,t.a*2.2); }
`;
