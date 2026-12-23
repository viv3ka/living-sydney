import { describe, expect, it } from 'vitest';
import { author, best, credit, facts, infoFor, match, norm, opening, Register, searches, shipKey, spacing, validImo, worth, type WdItem } from '../server/src/adapters/sea/_ships.ts';
import { Fleet, saneLength, SEA } from '../server/src/adapters/sea/_ais.ts';
import type { AdapterContext } from '../server/src/core/adapter.ts';

/** A Wikidata claim as wbgetentities returns it. */
const item = (v: unknown, o: { rank?: 'preferred' | 'normal' | 'deprecated'; q?: Record<string, unknown> } = {}) => ({
  mainsnak: { snaktype: 'value', datavalue: { value: v } }, rank: o.rank ?? 'normal',
  ...(o.q ? { qualifiers: Object.fromEntries(Object.entries(o.q).map(([p, x]) => [p, [{ datavalue: { value: x } }]])) } : {}),
});
const Q = (id: string) => ({ 'entity-type': 'item', id });
const year = (y: number) => ({ time: `+${y}-00-00T00:00:00Z`, precision: 9 });

/** Royal Princess as Wikidata held her on 5 December 2026, trimmed to what the panel reads. */
const royal: WdItem = {
  id: 'Q3014295', labels: { en: { value: 'Royal Princess' } }, descriptions: { en: { value: 'cruise ship operated by Princess Cruises' } },
  aliases: { en: [{ value: 'IMO 9584712' }] }, sitelinks: { enwiki: { title: 'Royal Princess (2012)', url: 'https://en.wikipedia.org/wiki/Royal_Princess_(2012)' } },
  claims: {
    P31: [item(Q('Q39804'))], P289: [item(Q('Q3211627'))], P176: [item(Q('Q1327429'))], P8047: [item(Q('Q23635'))], P137: [item(Q('Q745700'))], P127: [item(Q('Q1044059'))],
    P458: [item('9584712')], P587: [item('310661000')], P729: [item(year(2013))], P1093: [item({ amount: '+142714', unit: '1' })],
    P18: [item('Royal Princess (9038666095).jpg')], P373: [item('IMO 9584712')],
  },
};
const labels = new Map([['Q39804', 'cruise ship'], ['Q3211627', 'Royal-class cruise ship'], ['Q1327429', 'Fincantieri'], ['Q23635', 'Bermuda'], ['Q745700', 'Princess Cruises'], ['Q1044059', 'Carnival Corporation & plc']]);
/** An MMSI once Tu Qiang's, now broadcast by Golden Leader. */
const tuQiang: WdItem = { id: 'Q1', labels: { en: { value: 'Tu Qiang' } }, claims: { P587: [item('351385000')] } };
const sydney2000: WdItem = { id: 'Q6720103', labels: { en: { value: 'MV Sydney 2000' } }, claims: { P587: [item('503713000')], P458: [item('9170690')] } };

describe('ship identifiers', () => {
  it('checks an IMO number by its check digit', () => {
    for (const n of [9584712, 4764070, 1072696, 8676788]) expect(validImo(n), String(n)).toBe(true);
    for (const n of [954861500, 9584713, 584712, 0, undefined, 'IMO 9584712']) expect(validImo(n), String(n)).toBe(false);
  });
  it('compares names without prefixes, years, accents or case', () => {
    expect(norm('MV Sydney 2000')).toBe(norm('SYDNEY 2000'));
    expect(norm('Søren Larsen (ship, 1949)')).toBe(norm('SOREN LARSEN'));
    expect(norm('HMAS Sydney')).toBe('sydney');
    expect(norm('Svitzer Mercur')).not.toBe(norm('SVITZER MAITLAND'));
  });
  it('keys a ship by IMO number, or by MMSI only together with its name', () => {
    expect(shipKey(9584712, '310661000', 'ROYAL PRINCESS')).toBe('imo:9584712');
    expect(shipKey(954861500, '518998245', 'MASTEKA 2')).toBe('mmsi:518998245:masteka2');
    expect(shipKey(undefined, '503713000', undefined)).toBeUndefined();
    expect(shipKey(undefined, '003669999', 'SHORE STATION')).toBeUndefined();
  });
});

describe('matching a ship to its record', () => {
  it('trusts an IMO number even when the ship has been renamed since', () => {
    const mercur: WdItem = { id: 'Q2', labels: { en: { value: 'Svitzer Mercur' } }, claims: { P458: [item('9324796')] } };
    expect(match({ key: 'imo:9324796', imo: 9324796, mmsi: '503624000', name: 'SVITZER MAITLAND' }, [mercur])?.id).toBe('Q2');
  });
  it('takes an MMSI only with the same name', () => {
    expect(match({ key: 'k', mmsi: '503713000', name: 'SYDNEY 2000' }, [sydney2000])?.id).toBe('Q6720103');
    expect(match({ key: 'k', imo: 9805130, mmsi: '351385000', name: 'GOLDEN LEADER' }, [tuQiang])).toBeUndefined();
  });
  it('refuses an MMSI and name whose record names another IMO number', () => {
    expect(match({ key: 'k', imo: 9584712, mmsi: '503713000', name: 'SYDNEY 2000' }, [sydney2000])).toBeUndefined();
  });
  it('ignores deprecated statements and prefers the record with an article', () => {
    const old: WdItem = { id: 'Q3', claims: { P458: [item('9584712', { rank: 'deprecated' })] } };
    const bare: WdItem = { id: 'Q4', claims: { P458: [item('9584712')] } };
    expect(match({ key: 'k', imo: 9584712 }, [old])).toBeUndefined();
    expect(match({ key: 'k', imo: 9584712 }, [bare, royal])?.id).toBe('Q3014295');
  });
  it('believes the preferred, current statement', () => {
    const e: WdItem = { id: 'Q5', claims: { P137: [item(Q('Q10'), { q: { P580: year(2001), P582: year(2010) } }), item(Q('Q11'), { q: { P580: year(2010) } }), item(Q('Q12'), { q: { P580: year(1990) } })] } };
    expect(best(e, 'P137').id).toBe('Q11');
    expect(best({ id: 'Q6', claims: { P8047: [item(Q('Q20')), item(Q('Q21'), { rank: 'preferred' })] } }, 'P8047').id).toBe('Q21');
  });
  it('searches for a batch in as few requests as the search allows', () => {
    const wants = [...Array.from({ length: 30 }, (_, i) => ({ key: String(i), mmsi: String(503000000 + i), name: 'SHIP ' + i })), { key: 'p', imo: 9584712, mmsi: '310661000', name: 'ROYAL PRINCESS' }, { key: 'q', imo: 9584712 }];
    const s = searches(wants);
    expect(s.every((x) => x.startsWith('haswbstatement:') && x.length <= 300)).toBe(true); expect(s.length).toBe(2);
    expect(s.join('|').match(/P458=9584712/g)?.length).toBe(1); // asked once, and by IMO number alone
    expect(s.join('|').match(/P587=/g)?.length).toBe(30);
    expect(searches([{ key: 'k', mmsi: '503000001' }])).toEqual([]); // no name, so the MMSI cannot be trusted
  });
  it('keeps inside Wikimedia\'s limit for clients without contact details', () => {
    expect(spacing('')).toBe(20e3); expect(spacing('open-data-client/1.0')).toBe(20e3);
    expect(spacing('living-city/1.0 (https://example.org/contact)')).toBe(1e3); expect(spacing('living-city/1.0 (ops@example.org)')).toBe(1e3);
  });
});

describe('what More info shows', () => {
  it('lists the facts a reader wants, in order', () => {
    expect(facts(royal, labels, { key: 'imo:9584712', imo: 9584712, mmsi: '310661000', name: 'ROYAL PRINCESS' })).toEqual([
      ['Type', 'Cruise ship'], ['Class', 'Royal-class cruise ship'], ['In service from', '2013'], ['Builder', 'Fincantieri'], ['Flag', 'Bermuda'],
      ['Operator', 'Princess Cruises'], ['Owner', 'Carnival Corporation & plc'], ['Gross tonnage', '142,714'], ['IMO', '9584712'], ['MMSI', '310661000'],
    ]);
  });
  it('says when the record knows the ship by another name, and keeps only the hull\'s facts', () => {
    const f = facts(royal, labels, { key: 'imo:9584712', imo: 9584712, name: 'SOMETHING ELSE' });
    expect(f.map(([k]) => k)).toEqual(['Listed as', 'Type', 'Class', 'In service from', 'Builder', 'Gross tonnage', 'IMO']);
    expect(f[0]).toEqual(['Listed as', 'Royal Princess']);
    expect(facts({ id: 'Q7', labels: { en: { value: 'IMO 9289893' } }, claims: {} }, labels, { key: 'k', name: 'X' })).toEqual([]);
  });
  it('gives a ship\'s size, deadweight and call sign, in metres and tonnes', () => {
    // ICS Allegiance as Wikidata held her on 5 December 2026: a bot's record, no article or photo
    const ics: WdItem = { id: 'Q84255515', labels: { en: { value: 'ICS Allegiance' } }, claims: {
      P31: [item(Q('Q11446'))], P458: [item('9587427')], P2317: [item('C6CI4')], P729: [item(year(2011))], P532: [item(Q('Q2467'))], P8047: [item(Q('Q778'))],
      P1093: [item({ amount: '+4386', unit: '1' })], P4519: [item({ amount: '+6105', unit: 'http://www.wikidata.org/entity/Q191118' })],
      P2043: [item({ amount: '+92.7', unit: 'http://www.wikidata.org/entity/Q11573' })], P2049: [item({ amount: '+18.6', unit: 'http://www.wikidata.org/entity/Q11573' })],
      P2262: [item({ amount: '+7.012', unit: 'http://www.wikidata.org/entity/Q11573' })], P5006: [item('35374')],
    } };
    const l = new Map([['Q11446', 'ship'], ['Q2467', 'Nassau'], ['Q778', 'The Bahamas']]), w = { key: 'imo:9587427', imo: 9587427, mmsi: '311000480', name: 'ICS ALLEGIANCE' };
    expect(facts(ics, l, w)).toEqual([
      ['In service from', '2011'], ['Flag', 'The Bahamas'], ['Port of registry', 'Nassau'], ['Gross tonnage', '4,386'], ['Deadweight', '6,105 t'],
      ['Size', '92.7 m long, 18.6 m beam, 7 m draught'], ['IMO', '9587427'], ['MMSI', '311000480'], ['Call sign', 'C6CI4'],
    ]);
    expect(worth(infoFor(ics, l, w))).toBe(true);
    // DNV's register is linked for its type, builder and owners, never copied: its terms forbid reproduction
    expect(infoFor(ics, l, w).register).toBe('https://vesselregister.dnv.com/vesselregister/details/35374');
    expect(infoFor(royal, labels, w).register).toBeUndefined();
    // feet become metres; a unit it cannot read is left out rather than guessed
    const feet: WdItem = { id: 'Q8', claims: { P2043: [item({ amount: '+100', unit: 'http://www.wikidata.org/entity/Q3710' })], P2049: [item({ amount: '+5', unit: 'http://www.wikidata.org/entity/Q174789' })] } };
    expect(facts(feet, l, { key: 'k' })).toEqual([['Size', '30.5 m long']]);
    // a renamed ship's call sign may be its old flag's
    expect(facts(ics, l, { ...w, name: 'SOMETHING ELSE' }).map(([k]) => k)).not.toContain('Call sign');
  });
  it('builds the record the panel reads', () => {
    const s = infoFor(royal, labels, { key: 'imo:9584712', imo: 9584712, name: 'ROYAL PRINCESS' }, { summary: 'Royal Princess is a Royal-class cruise ship.' }, { src: 'https://thumb.wikimedia.org/x.jpg', page: 'https://commons.wikimedia.org/wiki/File:X.jpg', credit: 'Barry Skeates, CC BY 2.0' }, 1);
    expect(s).toMatchObject({ q: 'Q3014295', name: 'Royal Princess', about: 'Cruise ship operated by Princess Cruises', article: 'https://en.wikipedia.org/wiki/Royal_Princess_(2012)', commons: 'https://commons.wikimedia.org/wiki/Category:IMO_9584712', t: 1 });
    expect(s.topic).toBeUndefined();
    expect(infoFor(royal, labels, { key: 'k', imo: 9584712 }, { summary: 'The Freshwater class is a class of ferry.', topic: 'Freshwater-class ferry' }).topic).toBe('Freshwater-class ferry');
  });
  it('offers More info only when the record adds something', () => {
    const base = { q: 'Q9', name: 'X', t: 1 };
    expect(worth({ ...base, facts: [['IMO', '9584712'], ['MMSI', '310661000'], ['Flag', 'Malta']] })).toBe(false);
    expect(worth({ ...base, facts: [['Flag', 'Malta'], ['Gross tonnage', '499']] })).toBe(true);
    expect(worth({ ...base, facts: [], summary: 'A ship.' })).toBe(true);
  });
  it('credits a photo by its author and licence, and drops one without a licence', () => {
    expect(credit({ Artist: { value: '<a rel="nofollow" class="external text" href="https://www.flickr.com/people/barryskeates">Barry Skeates</a>' }, LicenseShortName: { value: 'CC BY 2.0' } })).toBe('Barry Skeates, CC BY 2.0');
    expect(credit({ Credit: { value: '<span class="int-own-work" lang="en">Own work</span>' }, LicenseShortName: { value: 'CC BY-SA 4.0' } })).toBe('Own work, CC BY-SA 4.0');
    expect(credit({ Artist: { value: 'Someone' } })).toBeUndefined();
  });
  it('names the photographer when the author field holds a whole credit template', () => {
    // Fortunagracht's photo on 5 December 2026, trimmed: a table asking for "© Peter Potrowl", with links, an icon and donations
    const potrowl = '<table style="margin: 1.5em auto"><tbody><tr><td><i><a href="https://upload.wikimedia.org/x.jpg" class="internal"><b>This illustration</b></a> <b>was made by</b> </i>'
      + '<b><a href="//commons.wikimedia.org/wiki/User:Peter17" title="User:Peter17">Peter Potrowl</a></b><i>.</i>\n<p>Please credit this with : <b>© Peter Potrowl</b> in the immediate vicinity of the image. '
      + 'A link to my website <a rel="nofollow" class="external text" href="https://www.sitemai.eu">sitemai.eu</a> would be much appreciated but isn\'t mandatory.</p></td></tr></tbody></table>';
    expect(credit({ Artist: { value: potrowl }, LicenseShortName: { value: 'CC BY-SA 4.0' } })).toBe('© Peter Potrowl, CC BY-SA 4.0');
    // a Creator template's card: the vCard name, not the dates and descriptions around it
    expect(author('<div class="vcard"><table><tr><th>Creator</th><td><span class="fn value"><a href="https://www.wikidata.org/wiki/Q1">Allan Green</a></span> (1878–1954)</td></tr><tr><td>Australian photographer, known for ships at Port Phillip and for much else besides</td></tr></table></div>')).toBe('Allan Green');
    // a long field with no name to find gives its first sentence
    expect(author('Photographed from the pilot boat at the Heads. Taken on a long afternoon in a strong southerly with the ship well under way.')).toBe('Photographed from the pilot boat at the Heads');
    // short ones are left as they are
    expect(author('Bernard Spragg. NZ from Christchurch, New Zealand')).toBe('Bernard Spragg. NZ from Christchurch, New Zealand');
  });
  it('cuts an article at a sentence', () => {
    const t = 'First sentence is here. ' + 'Second goes on and on. '.repeat(40);
    expect(opening(t, 120)).toBe('First sentence is here. Second goes on and on. Second goes on and on. Second goes on and on. Second goes on and on.');
    expect(opening('  short  ')).toBe('short');
  });
});

describe('the ship register', () => {
  const ctx = () => { const kv = new Map<string, unknown>(); return { kv, cacheGet: (k: string) => kv.get(k), cacheSet: (k: string, v: unknown) => kv.set(k, structuredClone(v)), log: () => {} } as unknown as AdapterContext & { kv: Map<string, unknown> }; };
  const info = { q: 'Q3014295', name: 'Royal Princess', facts: [], photo: { src: 'https://thumb.wikimedia.org/x.jpg', page: 'p', credit: 'c' }, t: 1 };
  it('queues a ship once, answers once it is looked up, and remembers across a restart', () => {
    const c = ctx(), r = new Register(); r.attach(c);
    expect(r.ask(9584712, '310661000', 'ROYAL PRINCESS')).toBeUndefined(); r.ask(9584712, '310661000', 'ROYAL PRINCESS');
    expect(r.ask(undefined, '503000001', 'FAIR WIND')).toBeUndefined();
    const batch = r.next(20); expect(batch.map((w) => w.key)).toEqual(['imo:9584712', 'mmsi:503000001:fairwind']);
    r.record(batch, new Map([['imo:9584712', info]]));
    expect(r.ask(9584712, '310661000', 'ROYAL PRINCESS')).toBe('Q3014295'); expect(r.ask(undefined, '503000001', 'FAIR WIND')).toBeUndefined();
    expect(r.next(20)).toEqual([]); expect(r.isPhoto('https://thumb.wikimedia.org/x.jpg')).toBe(true); expect(r.isPhoto('https://example.com/x.jpg')).toBe(false);
    const again = new Register(); again.attach(c);
    expect(again.ask(9584712, '310661000', 'ROYAL PRINCESS')).toBe('Q3014295'); expect(again.get('Q3014295')?.name).toBe('Royal Princess');
    expect(again.isPhoto('https://thumb.wikimedia.org/x.jpg')).toBe(true); expect(again.next(20)).toEqual([]);
  });
  it('looks a record made by an earlier revision up again, and serves it meanwhile', () => {
    const c = ctx(); c.kv.set('index', [['imo:9584712', { q: 'Q3014295', t: Date.now() }], ['mmsi:503000001:fairwind', { t: Date.now() }]]); c.kv.set('q:Q3014295', info);
    const r = new Register(); r.attach(c);
    expect(r.ask(9584712, '310661000', 'ROYAL PRINCESS')).toBe('Q3014295'); expect(r.ask(undefined, '503000001', 'FAIR WIND')).toBeUndefined();
    const batch = r.next(20); expect(batch.map((w) => w.key)).toEqual(['imo:9584712']); // a ship found to have no record is not asked about again
    r.record(batch, new Map([['imo:9584712', info]]));
    r.ask(9584712, '310661000', 'ROYAL PRINCESS'); expect(r.next(20)).toEqual([]);
  });
  it('marks a named ship for its More info button, and never asks about a small private boat', () => {
    const [s, w, n, e] = SEA, lat = (s + n) / 2, lon = (w + e) / 2, fleet = new Fleet('test', ctx());
    fleet.learn('503000777', { name: 'QUIET ONE', type: 37, length: 9 });
    fleet.learn('310661000', { name: 'ROYAL PRINCESS', type: 60, length: 330, imo: 9584712 });
    const boat = fleet.entity({ mmsi: '503000777', lat, lon, t: Date.now() }), ship = fleet.entity({ mmsi: '310661000', lat, lon, t: Date.now() });
    expect(boat?.props.mmsi).toBeUndefined(); expect('wikidata' in (boat?.props ?? {})).toBe(false);
    expect(ship?.props.mmsi).toBe('310661000');
  });
  it('knows the Water Police by their WP designation, small as their boats are', () => {
    const [s, w, n, e] = SEA, lat = (s + n) / 2, lon = (w + e) / 2, fleet = new Fleet('test', ctx());
    fleet.learn('503000041', { name: 'WP41', length: 9 }); fleet.learn('503000026', { name: 'WP 26', type: 55, length: 19 }); fleet.learn('503000027', { name: 'WPX ONE', type: 37, length: 8 });
    const [a, b, c] = ['503000041', '503000026', '503000027'].map((mmsi) => fleet.entity({ mmsi, lat, lon, t: Date.now() }));
    expect(a?.label).toBe('WP41'); expect(a?.props.class).toBe('police'); expect(a?.props.type).toBe('Water Police');
    expect(b?.label).toBe('WP 26'); expect(b?.props.class).toBe('police');
    expect(c?.props.class).toBe('pleasure');
  });

  it('knows container ships by their lines\' names, Maersk first or last, and Hapag-Lloyd\'s Express only when big', () => {
    const [s, w, n, e] = SEA, lat = (s + n) / 2, lon = (w + e) / 2, fleet = new Fleet('test', ctx()), cls = (name: string, length: number, type = 71) => {
      const mmsi = String(563000000 + length + name.length); fleet.learn(mmsi, { name, type, length }); return fleet.entity({ mmsi, lat, lon, t: Date.now() })?.props.class; };
    for (const name of ['ONE SAN DIEGO', 'ANL GIPPSLAND', 'CNC JAWA', 'HYUNDAI SHANGHAI', 'KOTA LAWA', 'SAN NICOLAS MAERSK', 'MSC DAVAO III']) expect(cls(name, 260)).toBe('container');
    expect(cls('BERLIN EXPRESS', 335)).toBe('container');
    expect(cls('SPIRIT EXPRESS', 120)).toBe('cargo');
    expect(cls('NAVIOS INDIGO', 260)).toBe('cargo');
  });
  it('knows warships by their navy\'s prefix or the word WARSHIP, whatever type they report, and keeps the prefix in capitals', () => {
    const [s, w, n, e] = SEA, lat = (s + n) / 2, lon = (w + e) / 2, fleet = new Fleet('test', ctx()), see = (name: string, type?: number) => {
      const mmsi = String(503000000 + name.length * 7 + (type ?? 0)); fleet.learn(mmsi, { name, type, length: 118 }); return fleet.entity({ mmsi, lat, lon, t: Date.now() })!; };
    for (const name of ['HMAS TOOWOOMBA', 'WARSHIP TOOWOOMBA ', 'AUSTRALIAN WARSHIP', 'NUSHIP PILBARA', 'HMNZS TE MANA', 'US WARSHIP 65', 'JS AKIZUKI']) expect(see(name).props.class).toBe('navy');
    expect(see('HMAS CANBERRA', 90).label).toBe('HMAS Canberra');
    expect(see('JS AKIZUKI').label).toBe('JS Akizuki');
    expect(see('SPIRIT OF THE NAVY', 35).props.type).toBe('Naval vessel');
  });
  it('doubts a length keyed in without its decimal point, and keeps every real ship its size', () => {
    expect(saneLength({ type: 37, length: 149 })).toBe(14.9); // a yacht in a marina berth, drawn as long as a ship
    expect(saneLength({ type: 36, length: 100, beam: 3 })).toBe(10);
    expect(saneLength({ type: 50, length: 129, imo: 134381696 })).toBe(12.9); // not a valid IMO number
    expect(saneLength({ type: 37, length: 650 })).toBeUndefined();
    expect(saneLength({ type: 37, length: 66, beam: 7 })).toBeUndefined();
    for (const x of [{ type: 60, length: 330, imo: 9584712 }, { type: 60, length: 60, beam: 17 }, { type: 37, length: 44, beam: 7 }, { type: 71, length: 260 }, { type: 35, length: 118 }, { type: 60, length: 42 }, { type: 37, length: 9 }, {}])
      expect(saneLength(x)).toBe((x as { length?: number }).length);
    const [s, w, n, e] = SEA, fleet = new Fleet('test', ctx()); fleet.learn('503000778', { name: 'QUIET TWO', type: 37, length: 149 });
    const boat = fleet.entity({ mmsi: '503000778', lat: (s + n) / 2, lon: (w + e) / 2, t: Date.now() });
    expect(boat?.props.length).toBe(14.9); expect(boat?.label).toBe('Pleasure craft'); expect(boat?.props.mmsi).toBeUndefined(); // small again, so not named
  });
});
