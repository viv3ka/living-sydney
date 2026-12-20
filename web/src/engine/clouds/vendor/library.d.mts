export interface CloudKind { kind: number; name: string; span: [number, number, number]; center: number; focus: [number, number, number]; distance: number; pitch: number; fov: number; extinction: number }
export const clouds: Record<string, CloudKind>;
export const lighting: Record<string, Record<string, any>>;
export const defaults: Readonly<Record<string, any>>;
