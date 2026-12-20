export const grid: [number, number, number];
export function generator(seed: number): () => number;
export function buildForm(id: string, seed: number): { data: Uint8Array; offset: [number, number, number]; lobes: Float32Array };
