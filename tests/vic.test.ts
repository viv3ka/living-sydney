import { describe, expect, it } from 'vitest';
import { readFileSync } from 'node:fs';
import { bureau, calls, hush, incident, read, suburb, warning } from '../server/src/adapters/civic/vicemergency.ts';
import { danger, day } from '../server/src/adapters/env/cfa-fire-danger.ts';
import { planned, plannedEvents, plannedKept, recurrence, timetable, unplanned } from '../server/src/adapters/roads/vic-disruptions.ts';
import { latestQuarter, parking, pedestrians, span, tally, usual } from '../server/src/adapters/roads/melbourne-sensors.ts';
import { LAYERS, layerOfEntity, layerOfEvent } from '../web/src/live/layers.ts';
import { HERE, cityTime, xmlAll } from '../server/src/core/adapter.ts';
import { Intelligence } from '../server/src/intel/engine.ts';
import { Store } from '../server/src/core/store.ts';
import { CITY } from '../shared/city.ts';
import type { CityEvent } from '../shared/model.ts';

/** Victoria's feeds and the City of Melbourne's sensors, tested where their adapters load (`CITY=melbourne npm test`). */
const VIC = HERE.has('AU-VIC'), MEL = HERE.has('melbourne');
const text = (f: string) => readFileSync(new URL(`./fixtures/melbourne/${f}`, import.meta.url), 'utf8');
const fx = (f: string) => JSON.parse(text(f));
const clone = <T>(x: T): T => JSON.parse(JSON.stringify(x));
/** Anything that looks like an email address or an Australian phone number. */
const CONTACT = /@|\b0[2-478](?:[\s-]?\d){8}\b|\b1[38]00(?:[\s-]?\d){6}\b|\+61/;

// 4 December 2026 was a Friday; Melbourne was on daylight time, eleven hours ahead of UTC
const at = (d: number, hour: number, min = 0) => Date.UTC(2026, 11, d, hour - 11, min);

describe.runIf(VIC)('VicEmergency', () => {
  const file = fx('vicemergency-osom.json'), now = Date.parse('2026-12-04T05:15:00Z');
  const feature = (match: (p: any) => boolean) => clone(file.features.find((f: any) => match(f.properties)));
  const box = (lat: number, lon: number, r = 0.05) => [[lon - r, lat - r], [lon + r, lat - r], [lon + r, lat + r], [lon - r, lat + r], [lon - r, lat - r]];

  it('keeps nothing from the sample that is a house fire, a crash, a rescue or another triple-zero call', () => {
    // inside the map the sample holds a structure fire, a building fire, a road accident, a rescue and an "other" call
    expect(read(file, now)).toEqual([]);
    expect(JSON.stringify(read(file, now))).not.toMatch(/Watsonia|Essendon|Beveridge|Dandenong|Donnybrook/);
  });

  it('shows a fire in vegetation found by a triple-zero call by its suburb, to about a kilometre', () => {
    const f = feature((p) => /St James Ct/.test(p.location)); f.properties.category2 = 'Grass Fire'; f.properties.status = 'Going';
    const e = incident(f, now)!;
    expect(e.title).toBe('Grass fire, Watsonia (going)'); expect(e.place).toBe('Watsonia');
    expect(JSON.stringify(e)).not.toMatch(/St James/);
    expect(e.lat).toBe(Math.round(e.lat! * 100) / 100); expect(e.lon).toBe(Math.round(e.lon! * 100) / 100);
    expect(e.props.location).toBe('suburb only'); expect(e.severity).toBe(1); expect(e.kind).toBe('emergency-alert');
    expect(layerOfEvent(e)?.id).toBe('weatheralerts');
  });

  it('leaves out fires in buildings and vehicles, and fires that are out', () => {
    const f = feature((p) => /St James Ct/.test(p.location)); f.properties.status = 'Going';
    expect(incident(f, now)).toBeUndefined(); // a structure fire
    f.properties.category2 = 'Car Fire'; expect(incident(f, now)).toBeUndefined();
    f.properties.category2 = 'Scrub Fire'; f.properties.status = 'Safe'; expect(incident(f, now)).toBeUndefined();
    const b = feature((p) => /Dennis St/.test(p.location)); expect(incident(b, now)).toBeUndefined(); // a building fire
    b.properties.category2 = 'Scrub Fire'; expect(incident(b, now)?.title).toBe('Scrub fire, Dandenong (under control)');
    expect(incident(b, now)?.severity).toBe(0);
  });

  it('names a planned burn by the distance its location gives, and gives it no severity', () => {
    const f = feature((p) => p.category1 === 'Planned Burn'); f.geometry.coordinates = [145.2, -37.7];
    const e = incident(f, now)!;
    expect(e.title).toBe('Planned burn, 10 km south of Yanakie (patrolled)'); expect(e.severity).toBe(0);
    expect(suburb('3.8Km Nw Of Woods Point')).toBe('3.8 km north-west of Woods Point');
  });

  /** A warning in the sample's shape, moved and raised as a test needs. */
  const warn = (o: Record<string, unknown>, geometry: unknown) => { const f = feature((p) => p.feedType === 'warning' && p.category2 === 'Fire'); Object.assign(f.properties, o); f.geometry = geometry; return f; };

  it('keeps a warning whose area touches the map, at its level, in the layer Sydney uses', () => {
    const f = warn({ category1: 'Advice', name: 'Advice', category2: 'Flood', cap: { event: 'Riverine Flood', category: 'Met', senderName: 'VICSES', contact: 'duty.officer@example.org' }, location: 'Maribyrnong River', action: 'Stay Informed' }, { type: 'Polygon', coordinates: [box(-37.77, 144.89)] });
    const e = warning(f, now)!;
    expect(e.title).toBe('Advice: riverine flood, Maribyrnong River'); expect(e.kind).toBe('flood'); expect(e.severity).toBe(1);
    expect(e.lat).toBeCloseTo(-37.77, 2); expect(Array.isArray(e.props.polygon)).toBe(true);
    expect(layerOfEvent(e)?.id).toBe('weatheralerts');
    // the warning's contact, an email address, is never read
    expect(JSON.stringify(e)).not.toMatch(/example\.org/);
  });

  it('mentions a serious bushfire just beyond the map without a position, and no other kind of fire', () => {
    const geo = { type: 'GeometryCollection', geometries: [{ type: 'Point', coordinates: [145.8, -37.75] }, { type: 'Polygon', coordinates: [box(-37.75, 145.8, 0.1)] }] };
    const e = warning(warn({ category1: 'Watch and Act', name: 'Watch and Act', action: 'Prepare to leave', location: 'Warburton' }, geo), now)!;
    expect(e.title).toMatch(/^Watch and act: bushfire, Warburton, \d+ km east of Melbourne \(prepare to leave\)$/);
    expect(e.lat).toBeUndefined(); expect(e.lon).toBeUndefined(); expect(e.severity).toBe(2);
    // at Community Information level, or for a fire in a factory, nothing is said
    expect(warning(warn({ location: 'Warburton' }, geo), now)).toBeUndefined();
    expect(warning(warn({ category1: 'Watch and Act', name: 'Watch and Act', cap: { event: 'Structure Fire', category: 'Fire' } }, geo), now)).toBeUndefined();
    // and nothing for a fire far beyond the edge
    const far = { type: 'GeometryCollection', geometries: [{ type: 'Point', coordinates: [147.5, -37.6] }, { type: 'Polygon', coordinates: [box(-37.6, 147.5, 0.1)] }] };
    expect(warning(warn({ category1: 'Emergency Warning', name: 'Emergency Warning' }, far), now)).toBeUndefined();
  });

  it('keeps the warning text but no phone number or email address in it', () => {
    const f = warn({ category1: 'Advice', name: 'Advice', location: 'Hurstbridge', text: 'Advice - Bushfire\nIssued 4 Dec 2026\nMore details at https://emergency.vic.gov.au/x\n\nA grass fire is burning near Hurstbridge. Call the VicEmergency Hotline on 1800 226 226 or email info@example.org; TTY 133 677; or 03 9123 4567.' }, { type: 'Polygon', coordinates: [box(-37.64, 145.19)] });
    const e = warning(f, now)!;
    expect(e.detail).toMatch(/A grass fire is burning near Hurstbridge/); expect(e.detail).not.toMatch(/Issued 4 Dec/);
    expect(e.detail).not.toMatch(CONTACT); expect(e.detail).not.toMatch(/1800 226 226|9123 4567/);
    expect(hush('Ring 0412 345 678 or +61 3 9123 4567 or 1300 555 555')).not.toMatch(/\d{3}/);
  });

  it('carries the Bureau\'s warnings that touch the map as weather alerts', () => {
    const f = feature((p) => /BOM/.test(p.sourceOrg)); Object.assign(f.properties, { name: 'Severe Thunderstorm Warning', webHeadline: 'Severe Thunderstorm Warning', location: 'Central' });
    f.geometry = { type: 'Polygon', coordinates: [box(-37.8, 145.0, 0.3)] };
    const e = bureau(f, now)!;
    expect(e.kind).toBe('weather-alert'); expect(e.severity).toBe(2); expect(e.title).toBe('Severe thunderstorm warning: Central');
    expect(e.url).toMatch(/^https:\/\//);
  });

  it('counts calls for SES help by suburb and kind, and places none of them on its own', () => {
    const tree = feature((p) => p.category1 === 'Tree Down'), fs = [0, 1, 2, 3].map((i) => { const f = clone(tree); Object.assign(f.properties, { id: 'SES:' + i, location: `${['Were', 'Bay', 'Male', 'Church'][i]} St, Brighton` }); f.geometry.coordinates = [144.999 + i * 0.003, -37.905 - i * 0.002]; return f; });
    const rescue = feature((p) => /Rescue/.test(p.category1)); rescue.geometry.coordinates = [145.0, -37.9]; rescue.properties.location = 'Brighton';
    const done = clone(fs[0]); done.properties.status = 'Complete';
    const es = calls([...fs, rescue, done], now);
    expect(es.length).toBe(1);
    const e = es[0];
    expect(e.title).toBe('Fallen trees: 4 calls to the SES, Brighton'); expect(e.props.sesCalls).toBe(4); expect(e.props.location).toBe('suburb only');
    expect(JSON.stringify(e)).not.toMatch(/\bSt\b/);
    expect(e.lat).toBe(Math.round(e.lat! * 100) / 100); expect(e.severity).toBe(0);
  });
});

describe('the storm rule', () => {
  it('counts calls for SES help, where a feed has them', () => {
    const now = Date.now(), s = new Store();
    s.setEnv({ key: 'weather', value: { gustMps: 21, text: 'Windy' }, t: now, source: 'weather-now', basis: 'observed' });
    const ev: CityEvent = { id: 'vicemergency:ses-tree:brighton', kind: 'emergency-alert', source: 'vicemergency', title: 'Fallen trees: 4 calls to the SES, Brighton', t: now - 6e5, severity: 0, basis: 'observed', lat: CITY.center.lat, lon: CITY.center.lon, props: { sesCalls: 4 } };
    s.putEvent(ev); new Intelligence(s, null).tick(now);
    const o = [...s.observations.values()].find((x) => x.id === 'storm');
    expect(o?.text).toBe('Windy coincides with 4 calls for help to the SES.'); expect(o?.certainty).toBe('correlation'); expect(o?.evidence).toEqual([ev.id]);
  });
});

describe.runIf(VIC)('CFA fire danger', () => {
  const xml = text('cfa-tfb-fdr-forecast.xml'), items = xmlAll(xml, 'item').map((i) => i.inner);

  it('reads a day\'s rating, ban and issue time for one district', () => {
    expect(day(items[0], 'Central')).toEqual({ date: '2026-12-04', ban: false, banText: 'NO - RESTRICTIONS MAY APPLY', rating: 'no rating', level: 0, issued: cityTime('2026-12-04 05:30') });
    // "North Central" is another district
    expect(day(items[0], 'North Central')?.rating).toBe('moderate');
    // the afternoon issues are written "16:00 PM"
    expect(day(items[1], 'Central')?.issued).toBe(cityTime('2026-12-04 16:00'));
  });

  it('says nothing on a day without a ban or a high rating', () => {
    const d = danger(xml, 'Central', at(4, 12));
    expect(d.events).toEqual([]); expect(d.reading).toMatchObject({ district: 'Central', today: 'no rating', banToday: false, banTomorrow: false });
    expect(d.t).toBe(cityTime('2026-12-04 05:30'));
  });

  it('warns of an extreme rating tomorrow, as Sydney\'s feed does', () => {
    // the sample rates the Mallee extreme on Sunday 6 December
    const e = danger(xml, 'Mallee', at(5, 12)).events;
    expect(e.map((x) => [x.title, x.severity])).toEqual([['Extreme fire danger forecast for tomorrow in the Mallee fire district', 1]]);
    expect(e[0].kind).toBe('emergency-alert'); expect(e[0].url).toMatch(/^https:\/\/www\.cfa\.vic\.gov\.au\//); expect(e[0].props.attribution).toMatch(/CC BY 3\.0 AU/);
  });

  it('makes a total fire ban an event', () => {
    // the sample has no ban; this one is made from it by changing Central's line
    const ban = xml.replace(/Central: NO - RESTRICTIONS MAY APPLY/g, 'Central: YES - TOTAL FIRE BAN IN FORCE');
    const e = danger(ban, 'Central', at(4, 12)).events;
    expect(e.map((x) => [x.title, x.severity])).toEqual([['Total fire ban today in the Central fire district', 2], ['Total fire ban declared for tomorrow in the Central fire district', 1]]);
  });

  it('fails rather than guesses', () => {
    expect(() => danger(xml, 'Gippsland', at(4, 12))).toThrow(/not found/);
    expect(() => danger(xml, 'Central', at(12, 12))).toThrow(/no forecast/);
  });
});

/**
 * Transport Victoria's road disruption APIs need a key, so no reply has been seen. These features follow the APIs' OpenAPI
 * schemas; their words (event types, impacts, descriptions) come from the VicTraffic file in tests/fixtures/melbourne, which
 * shows the same register's records.
 */
describe.runIf(VIC)('Transport Victoria road disruptions', () => {
  const now = at(4, 16, 10);
  const un = (o: Record<string, unknown> = {}, where = [144.9061, -37.6872]) => ({
    type: 'Feature', geometry: { type: 'Point', coordinates: where },
    properties: {
      eventId: '1004541', impactId: '1004542', eventLocationStatus: 'Active', numberLanesImpacted: '2', roadAccessType: null, created: '2026-12-04T04:49:47Z', lastUpdated: '2026-12-04T05:02:10Z', lastActive: null, lastClosed: null, nextUpdateDue: null, endTime: null,
      closedRoadName: 'MICKLEHAM ROAD', declaredRoadName: 'MICKLEHAM ROAD', reference: { localRoadName: null, roadAuthority: 'DTP', startIntersectionRoadName: 'FAWKNER STREET', startIntersectionLocality: 'WESTMEADOWS' },
      melway: null, socialMedia: null, weblinkURL: null, id: 'RID-RUD-INC1004541_RUD-IMP1004542', source: { sourceName: 'RID', sourceId: 'RUD-INC1004541' }, status: 'Active',
      eventType: 'Crash', eventSubType: 'Vehicle Collision', impact: { direction: 'Northbound', impactType: 'Lanes closed' },
      description: 'The northbound right lane and right turn lane of Mickleham Road are blocked at Fawkner Street, Westmeadows due to a vehicle collision. A truck and a motorcyclist were involved. Victoria Police on site.',
      vcsd: null, ...o,
    },
  });

  it('names a crash by its road and never by its parties', () => {
    const e = unplanned(un(), now)!;
    expect(e.title).toBe('Crash, Mickleham Road at Fawkner Street, Westmeadows');
    expect(e.detail).toBe('Lanes closed, northbound. The northbound right lane and right turn lane of Mickleham Road are blocked at Fawkner Street, Westmeadows due to a vehicle collision. Victoria Police on site.');
    expect(JSON.stringify(e)).not.toMatch(/truck|motorcycl/i);
    expect(e.kind).toBe('traffic'); expect(e.severity).toBe(1); expect(e.basis).toBe('observed'); expect(e.t).toBe(Date.parse('2026-12-04T05:02:10Z'));
    expect(layerOfEvent(e)?.id).toBe('roads');
  });

  it('marks a road shut today above one shut for weeks, and a fire track not at all', () => {
    const shut = { eventType: 'Equipment damage', eventSubType: 'Equipment damage', impact: { direction: 'Both directions', impactType: 'Road Closed' }, description: 'Closed both directions between Foott Road and Chadwick Road.' };
    const e = unplanned(un(shut), now)!;
    expect(e.title).toBe('Road closed: equipment damage, Mickleham Road at Fawkner Street, Westmeadows'); expect(e.kind).toBe('road-closure'); expect(e.severity).toBe(2);
    expect(unplanned(un({ ...shut, created: '2026-10-02T04:40:53Z' }), now)?.severity).toBe(1);
    expect(unplanned(un({ ...shut, roadAccessType: 'emergency', closedRoadName: 'Sunshine Wattle Trk' }), now)?.severity).toBe(0);
  });

  it('shows a towing job by its road and suburb only', () => {
    const e = unplanned(un({ eventType: 'Tow allocation', eventSubType: 'Stationary vehicle', source: { sourceName: 'TowAllocation', sourceId: 'T1' }, impact: { direction: null, impactType: 'No Blockage' }, closedRoadName: 'Mount Dandenong Road', reference: { startIntersectionRoadName: 'Maroondah Highway', startIntersectionLocality: 'Ringwood' }, description: 'TowAllocation - Mount Dandenong Road - Ringwood - Proceed with Caution' }, [145.2442, -37.8119]), now)!;
    expect(e.title).toBe('Stationary vehicle, Mount Dandenong Road, Ringwood'); expect(e.detail).toBeUndefined(); expect(e.severity).toBe(0);
    expect(e.lat).toBe(-37.812); expect(e.lon).toBe(145.244);
  });

  it('drops what is over or off the map, and hushes phone numbers', () => {
    expect(unplanned(un({ status: 'Resolved' }), now)).toBeUndefined();
    expect(unplanned(un({ eventLocationStatus: 'Inactive' }), now)).toBeUndefined();
    expect(unplanned(un({}, [146.5, -38.2]), now)).toBeUndefined();
    expect(unplanned(un({ eventType: 'Flooding', eventSubType: '', description: 'Water over road. Enquiries 1800 333 222.' }), now)?.detail).not.toMatch(/333/);
  });

  /** A planned disruption in the v1 schema's shape: a GeometryCollection, and the OneView wording VicTraffic shows. */
  const pl = (o: Record<string, unknown> = {}, impact: Record<string, unknown> = {}) => ({
    type: 'Feature', geometry: { type: 'GeometryCollection', geometries: [{ type: 'Point', coordinates: [145.2441, -37.9002] }, { type: 'LineString', coordinates: [[145.24, -37.9], [145.25, -37.9005], [145.26, -37.901]] }] },
    properties: {
      id: 'OV-IMP-0177904', source: { sourceName: 'OneView', sourceId: 'OV-0177904' }, status: 'Active', closedRoadName: 'FERNTREE GULLY ROAD ', startIntersectionRoadName: 'undefined', startIntersectionLocality: 'SCORESBY',
      localGovernmentArea: 'KNOX CITY', rmaClass: 'Arterial', eventType: 'Roadworks', eventSubtype: 'Planned roadworks', eventDueTo: 'Road Maintenance Works',
      impact: { direction: 'Eastbound', impactType: 'Lanes blocked', delay: '0 to 5 min', numberLanesImpacted: '1', speedLimitOnSite: '40', ...impact },
      duration: { start: '2022-07-25T14:00:00Z', end: '2027-03-19T13:00:00Z', recurrences: [] },
      description: 'Road Maintenance Works activities occurring between 26/07/2022 and 20/03/2027 during the following times: Weekdays 8:00 PM to 5:00 AM, Weekends 8:00 PM to 5:00 AM. Impact to traffic will be lanes closed eastbound.',
      lastUpdated: '2026-12-03T22:00:00Z', ...o,
    },
  });

  it('keeps routine roadwork quiet, and gives a night shift its own hours', () => {
    const e = planned(pl(), at(4, 23))!;
    expect(e.title).toBe('Roadworks, Ferntree Gully Road, Scoresby'); expect(e.kind).toBe('construction'); expect(e.severity).toBe(0); expect(e.basis).toBe('scheduled');
    expect([e.start, e.end]).toEqual([at(4, 20), at(5, 5)]); expect(e.props.state).toBe('live'); expect(e.props.speedLimit).toBe('40 km/h');
    expect(layerOfEvent(e)?.id).toBe('construction');
    const day = planned(pl(), at(4, 12))!;
    expect(day.props.state).toBeUndefined(); expect([day.start, day.end]).toEqual([Date.parse('2022-07-25T14:00:00Z'), Date.parse('2027-03-19T13:00:00Z')]);
  });

  it('lifts a carriageway shut for tonight\'s shift, but not a ramp', () => {
    const e = planned(pl({}, { impactType: 'Road Closed' }), at(4, 23))!;
    expect(e.title).toBe('Road closed: roadworks, Ferntree Gully Road, Scoresby'); expect(e.kind).toBe('road-closure'); expect(e.severity).toBe(1);
    expect(planned(pl({}, { impactType: 'Road Closed' }), at(4, 12))?.severity).toBe(0);
    expect(planned(pl({ closedRoadName: 'WEST GATE IN-WILLIAMSTOWN RAMP OF' }, { impactType: 'Closures' }), at(4, 23))?.severity).toBe(0);
  });

  it('leaves out work that is over or more than a day and a half off', () => {
    expect(planned(pl({ duration: { start: '2026-11-01T00:00:00Z', end: '2026-12-01T00:00:00Z' } }), now)).toBeUndefined();
    expect(planned(pl({ duration: { start: '2026-12-10T00:00:00Z', end: '2026-12-20T00:00:00Z' } }), now)).toBeUndefined();
  });

  it('reads a timetable from the description, and recurrences by their field names', () => {
    expect(timetable('… during the following times: Weekdays 8:00 PM to 5:00 AM, Weekends 7:00 AM to 4:00 PM. Impact …')).toEqual([{ fromDay: 'Weekdays', startTime: '8:00 PM', finishTime: '5:00 AM' }, { fromDay: 'Weekends', startTime: '7:00 AM', finishTime: '4:00 PM' }]);
    const nights = { startDay: 'Monday', daysDuration: 5, startTime: '20:00', duration: '09:00', allDay: false };
    expect(recurrence(nights, at(4, 23))).toEqual([at(4, 20), at(5, 5)]); // Friday night
    expect(recurrence(nights, at(5, 3))).toEqual([at(4, 20), at(5, 5)]); // early Saturday, the same shift
    expect(recurrence(nights, at(5, 23))).toBeNull(); // Saturday night
    expect(recurrence({ ...nights, startTime: '8:00 PM', duration: 'PT9H' }, at(4, 23))).toEqual([at(4, 20), at(5, 5)]);
    expect(recurrence({ startDay: '2026-12-04', daysDuration: 1, startTime: '00:00', duration: '0', allDay: true }, at(4, 9))).toEqual([at(4, 0), at(5, 0)]);
    expect(recurrence({ startDay: 'sometimes', startTime: 'later' }, now)).toBeUndefined();
    // with recurrences and no timetable in the description, the recurrences decide whether work is under way
    const e = planned(pl({ description: 'Night works.', duration: { start: '2026-11-30T00:00:00Z', end: '2026-12-20T00:00:00Z', recurrences: [nights] } }), at(5, 23))!;
    expect(e.props.state).toBeUndefined();
  });

  it('lets a crash go once half a day passes without word of it', () => {
    expect(unplanned(un(), at(5, 3))).toBeDefined(); // eleven hours on
    expect(unplanned(un(), at(5, 6))).toBeUndefined();
    expect(unplanned(un({ eventType: 'Flooding', eventSubType: 'Flood On Road' }), at(9, 6))?.severity).toBe(1); // a flooded road stays
  });

  // ---- real replies, captured with a key at midnight on Sunday 6 December 2026, Melbourne time --------------------------------
  const seen = Date.parse('2026-12-06T13:20:00Z'), noon = Date.parse('2026-12-07T01:00:00Z');
  const realUn = () => fx('tv-unplanned-disruptions-road.json').data.features as any[];
  const realPl = () => fx('tv-planned-disruptions-road.json').features as any[];
  const byId = (fs: any[], id: string) => fs.find((f) => f.properties.id === id);

  it('real reply: drops what the register marks Reopened, though its other fields still say lanes closed', () => {
    const fs = realUn();
    expect(byId(fs, 'Unplanned:RID:RUD-INC1043650_RUD-IMP1043651').properties.status).toBe('Reopened');
    expect(fs.map((f) => unplanned(f, seen)?.title).filter(Boolean)).toEqual([
      'Road closed: emergency incident, Kingston Road at Warrigal Road, Heatherton',
      'Road closed: hazard (road damage), Summerhill Road, Footscray, West Footscray',
    ]);
  });

  it('real reply: shows Active work in its shift, and leaves out a Pending permit whose window has opened', () => {
    const fs = realPl(), night = (id: string) => planned(byId(fs, id), seen), day = (id: string) => planned(byId(fs, id), noon);
    const grange = night('Planned:OneView:IMP-0169517:LOCSEG-00140223')!;
    expect([grange.kind, grange.severity, grange.props.state, grange.title]).toEqual(['road-closure', 1, 'live', 'Road closed: roadworks, Grange Road at Garden Avenue, Glen Huntly']);
    expect([grange.start, grange.end]).toEqual([Date.parse('2026-12-06T10:00:00Z'), Date.parse('2026-12-06T18:00:00Z')]); // 9 pm to 5 am
    expect([day('Planned:OneView:IMP-0169517:LOCSEG-00140223')?.kind, day('Planned:OneView:IMP-0169517:LOCSEG-00140223')?.props.state]).toEqual(['construction', undefined]);
    const permit = byId(fs, 'Planned:OneView:IMP-0197781:LOCSEG-00212733');
    expect(permit.properties.status).toBe('Pending'); expect(planned(permit, seen)).toBeUndefined(); expect(plannedKept(permit, seen)).toBe(false);
    // Pending before its start is work to come
    const soon = night('Planned:MTIA:21736')!;
    expect([soon.kind, soon.severity, soon.props.state, soon.title, soon.start]).toEqual(['construction', 0, undefined, 'Roadworks, Watsons Road bridge, Diggers Rest', Date.parse('2026-12-07T20:30:00Z')]);
  });

  it('lifts one road of a job, the busiest, and shows a segment repeated in the same words once', () => {
    const seg = (n: number, road: string, cls: string, job = 'IMP-1') => pl({ id: `Planned:OneView:${job}:LOCSEG-${n}`, closedRoadName: road, rmaClass: cls }, { impactType: 'Closures' });
    const es = plannedEvents([seg(1, 'MORRIS ROAD', 'MU'), seg(2, 'DOHERTYS ROAD', 'AO'), seg(3, 'MORRIS ROAD', 'MU'), seg(4, 'PUNT ROAD', 'AH', 'IMP-2')], at(4, 23));
    expect(es.map((e) => [e.title, e.severity])).toEqual([
      ['Road closed: roadworks, Punt Road, Scoresby', 1], ['Road closed: roadworks, Dohertys Road, Scoresby', 1], ['Road closed: roadworks, Morris Road, Scoresby', 0],
    ]);
    expect(es.every((e) => e.kind === 'road-closure')).toBe(true); // a lowered segment is still on the map as a closure
  });

  it('real reply: shows the night\'s work under way first, two records for one place and shift once', () => {
    expect(plannedEvents(realPl(), seen).map((e) => e.title)).toEqual([
      'Road closed: roadworks, Grange Road at Garden Avenue, Glen Huntly', 'Road closed: roadworks, Browns Road, Werribee',
      'Roadworks, Kings Way at Fitzpatrick Street, South Melbourne', 'Roadworks, Watsons Road bridge, Diggers Rest',
    ]);
  });

  it('real reply: reads the major projects register\'s names and words, and keeps a closure of many months quiet', () => {
    const e = planned(byId(realPl(), 'Planned:MTIA:17151'), seen)!;
    expect([e.title, e.place, e.kind, e.severity, e.props.state]).toEqual(['Road closed: roadworks, Browns Road, Werribee', 'Browns Road, Werribee', 'road-closure', 0, 'live']);
    expect(e.detail).toBe('Closures. Closed in both directions south of Alfred Road until late 2026.');
  });
});

describe.runIf(MEL)('City of Melbourne pedestrian counters', () => {
  const locations = fx('com-pedestrian-sensor-locations.json').results, newest = Date.parse('2026-12-04T05:55:00Z'), now = Date.parse('2026-12-04T06:33:00Z');

  it('uses only quarters and hours the table has every minute of', () => {
    expect(latestQuarter(newest)).toEqual({ quarter: [Date.parse('2026-12-04T05:30:00Z'), Date.parse('2026-12-04T05:45:00Z')], hour: [Date.parse('2026-12-04T04:00:00Z'), Date.parse('2026-12-04T05:00:00Z')] });
    expect(latestQuarter(Date.parse('2026-12-04T05:59:00Z')).quarter[1]).toBe(Date.parse('2026-12-04T06:00:00Z'));
    expect([span(at(4, 16, 30), at(4, 16, 45)), span(at(4, 11, 45), at(4, 12)), span(at(4, 15), at(4, 16)), span(at(4, 23), at(5, 0))]).toEqual(['4:30–4:45 pm', '11:45 am–12 pm', '3–4 pm', '11 pm–12 am']);
  });

  it('sums minute rows and the portal\'s own sums alike', () => {
    const minutes = fx('com-pedestrian-past-hour.json').results;
    expect(tally(minutes).get(45)).toEqual({ total: 153, one: 47, two: 106 });
    expect(tally([...minutes, ...minutes]).get(45)?.total).toBe(306);
    expect(tally(fx('streets/pedestrian-quarter.json')).get(3)).toEqual({ total: 518, one: 232, two: 286 });
  });

  const run = (alive = fx('streets/pedestrian-alive.json'), base = fx('streets/pedestrian-usual.json')) => {
    const { quarter, hour } = latestQuarter(newest);
    return pedestrians({ locations, alive, quarter: tally(fx('streets/pedestrian-quarter.json')), hour: tally(fx('streets/pedestrian-hour.json')), usual: usual(base, 15), q: quarter, h: hour, now });
  };

  it('shows each counter\'s newest quarter-hour, each way, its last hour and what that hour usually sees', () => {
    const es = run(), e = es.find((x) => x.id === 'com-pedestrian-past-hour:3')!;
    expect(es.length).toBe(6);
    expect(e.label).toBe('Pedestrian counter, Melbourne Central'); expect(e.kind).toBe('sensor'); expect(e.t).toBe(Date.parse('2026-12-04T05:45:00Z'));
    expect(e.props.readings).toEqual([
      { name: '4:30–4:45 pm', value: 518, unit: 'people' }, { name: 'Heading north', value: 232, unit: 'people' }, { name: 'Heading south', value: 286, unit: 'people' },
      { name: '3–4 pm', value: 2019, unit: 'people' }, { name: 'Usual, Fridays 3–4 pm', value: 1962, unit: 'people' },
    ]);
    expect(layerOfEntity(e)?.id).toBe('people');
  });

  it('leaves off a counter with no counts in the table, and a usual drawn from too few weeks', () => {
    expect(run(fx('streets/pedestrian-alive.json').filter((r: any) => r.location_id !== 11)).map((e) => e.id)).not.toContain('com-pedestrian-past-hour:11');
    const thin = fx('streets/pedestrian-usual.json').map((r: any) => ({ ...r, days: 5 }));
    expect(run(undefined, thin)[0].props.readings).toHaveLength(4);
  });
});

describe.runIf(MEL)('City of Melbourne parking bay sensors', () => {
  const now = Date.parse('2026-12-04T06:33:04Z'), es = parking(fx('streets/parking-sensors.json'), fx('streets/parking-bays.json'), fx('streets/parking-recent.json'), now);
  const of = (id: string) => es.find((e) => e.id === `com-parking-bay-sensors:${id}`)!;

  it('shows free and occupied bays per block, counting only sensors that are still reporting', () => {
    const e = of('segment-20141');
    expect(e.label).toBe('Parking bays, Exhibition Street between Little Collins Street and Bourke Street'); expect(e.kind).toBe('parking');
    expect(e.props.readings).toEqual([{ name: 'Free', value: 4, unit: 'bays' }, { name: 'Occupied', value: 2, unit: 'bays' }, { name: 'Not reporting', value: 2, unit: 'bays' }]);
    expect(e.t).toBe(Date.parse('2026-12-04T06:31:02Z'));
    expect(layerOfEntity(e)?.id).toBe('ev');
    // a bay whose row stopped coming with the newest batch (a silent relay) is not reporting, whatever its last state
    expect(of('segment-22048').props).toMatchObject({ free: 5, occupied: 0 });
    expect(of('segment-22048').props.readings).toContainEqual({ name: 'Not reporting', value: 1, unit: 'bays' });
  });

  it('groups bays the register does not place by their parking zone, and drops one where fewer than half report', () => {
    expect(of('zone-7183').label).toBe('Parking bays, zone 7183');
    expect(of('zone-7934')).toBeUndefined();
    expect(es.length).toBe(3);
    expect(JSON.stringify(es)).not.toMatch(/kerbside/i);
  });
});

describe('layers', () => {
  it.runIf(CITY.id !== 'melbourne')('keeps Melbourne\'s pedestrian counters out of other cities\' layer list', () => expect(LAYERS.map((l) => l.id)).not.toContain('people'));
  it.runIf(MEL)('lists the pedestrian counters in Melbourne, as walking and riding counters', () => expect(LAYERS.find((l) => l.id === 'people')?.name).toBe('Walking and riding counters'));
});
