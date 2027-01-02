import { describe, expect, it } from 'vitest';
import { matcher } from '../web/src/ui/match.ts';
const sc = (q: string, n: string) => matcher(q)?.(n) ?? 0;

describe('the search box', () => {
  it('finds a name however its marks are typed', () => {
    for (const q of ['ac/dc la', 'AC/DC La', 'acdc la', 'ac dc la', 'ac-dc la', 'acdc', 'ac/']) expect(sc(q, 'AC/DC Lane'), q).toBe(3);
    for (const q of ['ac/dc lane', 'acdc lane', 'ac dc lane']) expect(sc(q, 'AC/DC Lane'), q).toBe(5);
    for (const q of ["o'sullivan road", 'osullivan road', 'o sullivan road', 'o’sullivan road']) expect(sc(q, "O'Sullivan Road"), q).toBe(5);
    expect(sc('bell banksia', 'Bell-Banksia Link')).toBe(3); expect(sc('eltham yarra', 'Eltham - Yarra Glen Road')).toBe(3);
    expect(sc('kaferstrasse', 'Käferstrasse')).toBe(5); expect(sc('霍西爾', '霍西爾巷')).toBe(3);
  });
  it('scores plain names as it did', () => {
    expect(sc('hosier lane', 'Hosier Lane')).toBe(5); expect(sc('hos', 'Hosier Lane')).toBe(3); expect(sc('lane', 'Hosier Lane')).toBe(2); expect(sc('sier', 'Hosier Lane')).toBe(1); expect(sc('hosierlane', 'Hosier Lane')).toBe(0);
  });
  it('asks for a letter or a number', () => { for (const q of ['', ' ', '/', "'-"]) expect(matcher(q), q).toBeNull(); });
});
