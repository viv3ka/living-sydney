import { describe, expect, it } from 'vitest';
import { current, hazard, shift } from '../server/src/adapters/roads/livetraffic.ts';
import { fire, warning } from '../server/src/adapters/env/nsw-warnings.ts';
import { layerOfEvent } from '../web/src/live/layers.ts';
import { HERE } from '../server/src/core/adapter.ts';

/** New South Wales's feeds, tested where their adapters load. */
const NSW = HERE.has('AU-NSW');

// 3 December 2026 was a Thursday; Sydney was on daylight time, eleven hours ahead of UTC
const at = (day: number, hour: number, min = 0) => Date.UTC(2026, 11, day, hour - 11, min);
const thuNight = at(3, 23), thuNoon = at(3, 12), friEarly = at(4, 2);

/** A Live Traffic NSW hazard in the shape its files use. */
const lt = (o: Record<string, unknown> = {}, road: Record<string, unknown> = {}, where = [151.1387, -33.9528]) => ({
  type: 'Feature', id: 296801.0, geometry: { type: 'Point', coordinates: where },
  properties: {
    mainCategory: 'CRASH', subCategoryA: 'null', displayName: 'CRASH', incidentKind: 'Unplanned', ended: false, isMajor: false, created: thuNight - 20 * 60e3, lastUpdated: thuNight - 5 * 60e3, end: null,
    adviceA: 'Use an alternative route', adviceB: 'Avoid the area', adviceC: ' ', otherAdvice: '', attendingGroups: ['Emergency services', 'Transport for NSW'], periods: [], encodedPolylines: [], webLinks: [], speedLimit: -1,
    roads: [{ mainStreet: 'Princes Highway', crossStreet: 'Bay Street', secondLocation: 'Lister Avenue', locationQualifier: 'between', suburb: 'Rockdale', impactedLanes: [], ...road }], ...o,
  },
});
const night = { closureType: 'ROAD_CLOSURE', roadextent: 'Closed', direction: 'Westbound', fromDay: 'Thursday', startTime: '10:00pm', finishTime: '5:00am', toDay: '' };

describe.runIf(NSW)('Live Traffic NSW', () => {
  it('names a crash by its road and never by its parties', () => {
    const e = hazard(lt({ subCategoryA: 'Car, Pedestrian', displayName: 'CRASH Car, Pedestrian' }, { impactedLanes: [{ affectedDirection: 'Southbound', closedLanes: '', extent: 'Closed', numberOfLanes: '' }] }), 'incident', thuNight)!;
    expect(e.title).toBe('Road closed: crash, Princes Highway between Bay Street and Lister Avenue, Rockdale');
    expect(e.kind).toBe('road-closure'); expect(e.severity).toBe(2); expect(e.basis).toBe('observed'); expect(e.props.state).toBe('live');
    expect(e.detail).toMatch(/^Road closed, southbound\. Use an alternative route; Avoid the area\. Emergency services and Transport for NSW attending/);
    expect(layerOfEvent(e)?.id).toBe('roads');
  });
  it('says what broke down and how many lanes it takes', () => {
    const e = hazard(lt({ mainCategory: 'BREAKDOWN', subCategoryA: 'Truck', displayName: 'BREAKDOWN Truck' }, { crossStreet: 'Moorebank Avenue', locationQualifier: 'at', mainStreet: 'M5 Motorway', suburb: 'Moorebank', impactedLanes: [{ affectedDirection: 'Northbound', closedLanes: '1', extent: 'Lanes closed', numberOfLanes: '3' }] }), 'incident', thuNight)!;
    expect(e.title).toBe('Breakdown (truck), M5 Motorway at Moorebank Avenue, Moorebank'); expect(e.kind).toBe('traffic'); expect(e.severity).toBe(1);
    expect(e.detail).toMatch(/^1 of 3 northbound lanes closed/);
  });
  it('keeps a project name as a name', () => {
    const e = hazard(lt({ mainCategory: 'SCHEDULED ROADWORK', subCategoryA: 'Warringah Freeway Upgrade', displayName: 'SCHEDULED ROADWORK', incidentKind: 'Planned', start: at(1, 0), end: at(20, 0) }, { mainStreet: 'Warringah Freeway', crossStreet: '', suburb: 'North Sydney' }, [151.2103, -33.8344]), 'roadwork', thuNoon)!;
    expect(e.title).toBe('Roadwork: Warringah Freeway Upgrade, North Sydney'); // the street is not said twice
  });
  it('closes a road for roadwork only during its hours', () => {
    const work = lt({ mainCategory: 'SCHEDULED ROADWORK', subCategoryA: 'Resurfacing', displayName: 'SCHEDULED ROADWORK', incidentKind: 'Planned', start: at(1, 0), end: at(20, 0), periods: [night], attendingGroups: null, otherAdvice: '<p>Questions? Call the project team on 1800 684 490.</p>' });
    const on = hazard(work, 'roadwork', thuNight)!, off = hazard(work, 'roadwork', thuNoon)!, late = hazard(work, 'roadwork', friEarly)!;
    expect(on.kind).toBe('road-closure'); expect(on.props.state).toBe('live'); expect(on.severity).toBe(1); expect(on.detail).toMatch(/^Road closed, westbound\. Now: Thursday, 10:00pm to 5:00am/);
    expect(off.kind).toBe('construction'); expect(off.props.state).toBeUndefined(); expect(off.severity).toBe(0); expect(off.detail).toMatch(/^Times: Thursday/);
    expect(late.kind).toBe('road-closure'); // Thursday's night shift runs into Friday morning
    // the event's hours are tonight's shift, not the months the project runs; a carriageway shut is notable, a ramp is routine
    expect([on.start, on.end]).toEqual([at(3, 22), at(4, 5)]); expect([late.start, late.end]).toEqual([at(3, 22), at(4, 5)]); expect(off.start).toBe(at(1, 0));
    expect(hazard({ ...work, properties: { ...work.properties, roads: [{ ...work.properties.roads[0], mainStreet: 'M5 Motorway westbound off-ramp' }] } }, 'roadwork', thuNight)!.severity).toBe(0);
    expect(on.title).toBe('Road closed: roadwork (resurfacing), Princes Highway between Bay Street and Lister Avenue, Rockdale'); expect(off.title).toBe('Roadwork (resurfacing), Princes Highway between Bay Street and Lister Avenue, Rockdale');
    expect(on.detail).toContain('[phone]'); expect(on.detail).not.toMatch(/1800/);
    expect(layerOfEvent(off)?.id).toBe('construction');
  });
  it('reads weekly timetables in the city\'s own clock', () => {
    expect(current([{ ...night, fromDay: 'Weekday Nights' }], friEarly)).toBeTruthy();
    expect(current([{ ...night, fromDay: 'Weekend' }], thuNight)).toBeUndefined();
    expect(current([{ ...night, fromDay: 'Every Day', startTime: 'all day', finishTime: '' }], thuNoon)).toBeTruthy();
    expect(current([{ ...night, startTime: '7:00am', finishTime: '3:00pm' }], thuNoon)).toBeTruthy();
    expect(current([{ ...night, startTime: '7:00am', finishTime: '3:00pm' }], thuNight)).toBeUndefined();
    expect(shift({ startTime: '7:00am', finishTime: '3:00pm' }, thuNoon)).toEqual([at(3, 7), at(3, 15)]); expect(shift({ startTime: 'all day', finishTime: '' }, thuNoon)).toEqual([at(3, 0), at(4, 0)]);
  });
  it('gives a special event its own name and marks its closures', () => {
    const e = hazard(lt({ mainCategory: 'SPECIAL EVENT', displayName: 'Christmas Fair', incidentKind: 'Planned', start: at(5, 7), end: at(5, 22), attendingGroups: null, otherAdvice: '<p>Road closures and special event clearways will be in place on Darlinghurst Rd.</p>', webLinks: [{ linkText: 'Fair', linkURL: 'https://whatson.cityofsydney.nsw.gov.au/events/potts-point-christmas-fair' }] }, { mainStreet: 'Macleay Street', crossStreet: 'Darlinghurst Road', locationQualifier: 'at', suburb: 'Potts Point' }, [151.2248, -33.8731]), 'majorevent', thuNight)!;
    expect(e.title).toBe('Special event: Christmas Fair, Macleay Street at Darlinghurst Road, Potts Point'); expect(e.kind).toBe('road-closure'); expect(e.basis).toBe('scheduled'); expect(e.props.state).toBeUndefined();
    expect(e.url).toBe('https://whatson.cityofsydney.nsw.gov.au/events/potts-point-christmas-fair');
  });
  it('drops what is over, far off in time, or off the map', () => {
    expect(hazard(lt({ ended: true }), 'incident', thuNight)).toBeUndefined();
    expect(hazard(lt({ incidentKind: 'Planned', start: at(20, 0), end: at(21, 0) }), 'incident', thuNight)).toBeUndefined();
    expect(hazard(lt({ incidentKind: 'Planned', start: at(1, 0), end: at(2, 0) }), 'roadwork', thuNight)).toBeUndefined();
    expect(hazard(lt({}, {}, [148.386, -35.753]), 'incident', thuNight)).toBeUndefined();
  });
});

/** A Fires Near Me incident: a point, and for a mapped fire its burnt area as well. */
const rfs = (level: string, type: string, where: [number, number], o: { area?: boolean; status?: string } = {}) => ({
  type: 'Feature',
  geometry: o.area ? { type: 'GeometryCollection', geometries: [{ type: 'Point', coordinates: where }, { type: 'GeometryCollection', geometries: [{ type: 'Polygon', coordinates: [[[where[0] - 0.01, where[1] - 0.01], [where[0] + 0.01, where[1] - 0.01], [where[0] + 0.01, where[1] + 0.01], [where[0] - 0.01, where[1] + 0.01], [where[0] - 0.01, where[1] - 0.01]]] }] }] } : { type: 'Point', coordinates: where },
  properties: {
    title: 'MONA VALE RD, TERREY HILLS', category: level, guid: 'https://incidents.rfs.nsw.gov.au/api/v1/incidents/688361', pubDate: '3/12/2026 9:44:00 AM',
    description: `ALERT LEVEL: ${level} <br />LOCATION: MONA VALE RD, TERREY HILLS 2084 <br />COUNCIL AREA: Northern Beaches <br />STATUS: ${o.status ?? 'Being controlled'} <br />TYPE: ${type} <br />FIRE: Yes <br />SIZE: 22 ha <br />RESPONSIBLE AGENCY: Rural Fire Service <br />UPDATED: 3 Dec 2026 20:44`,
  },
});
const terreyHills: [number, number] = [151.224, -33.683], katoomba: [number, number] = [150.312, -33.714], lithgow: [number, number] = [150.157, -33.482], crescentHead: [number, number] = [152.967, -31.194];

describe.runIf(NSW)('NSW Rural Fire Service', () => {
  it('leads with the alert level when there is something to do', () => {
    const e = fire(rfs('Watch and Act', 'Bush Fire', terreyHills, { area: true }), thuNight)!;
    expect(e.title).toBe('Watch and act: bush fire, Mona Vale Rd, Terrey Hills'); expect(e.severity).toBe(2); expect(e.kind).toBe('emergency-alert'); expect(e.props.state).toBe('live');
    expect(e.detail).toBe('Being controlled. 22 ha. Rural Fire Service. Northern Beaches council area');
    expect(e.t).toBe(Date.UTC(2026, 11, 3, 9, 44)); // the feed's clock is UTC, day before month
    expect(e.lat).toBeCloseTo(-33.683, 3); expect((e.props.polygon as number[][]).length).toBe(5); expect((e.props.polygon as number[][])[0][0]).toBeLessThan(0);
    expect(layerOfEvent(e)?.id).toBe('weatheralerts');
  });
  it('shows a quiet fire quietly', () => {
    const e = fire(rfs('Not Applicable', 'Burn off', terreyHills, { status: 'Under control' }), thuNight)!;
    expect(e.title).toBe('Burn off, Mona Vale Rd, Terrey Hills (under control)'); expect(e.severity).toBe(0); expect(e.props.state).toBeUndefined();
    expect(fire(rfs('Advice', 'Grass Fire', terreyHills), thuNight)!.title).toBe('Grass fire, Mona Vale Rd, Terrey Hills (advice)');
  });
  it('leaves out house fires, vehicle fires and road accidents', () => {
    for (const type of ['Structure Fire', 'Car Fire', 'MVA/Transport', 'Other']) expect(fire(rfs('Advice', type, terreyHills), thuNight)).toBeUndefined();
  });
  it('places a fire at Katoomba, now that the map reaches it', () => {
    const e = fire(rfs('Watch and Act', 'Bush Fire', katoomba), thuNight)!; expect(e.lat).toBeCloseTo(-33.714, 3); expect(e.title).toBe('Watch and act: bush fire, Mona Vale Rd, Terrey Hills');
  });
  it('mentions a serious fire beyond the map without placing it', () => {
    const e = fire(rfs('Emergency Warning', 'Bush Fire', lithgow), thuNight)!;
    expect(e.title).toMatch(/^Emergency warning: bush fire, Mona Vale Rd, Terrey Hills, 1\d\d km (west|north-west) of Sydney$/); expect(e.lat).toBeUndefined(); expect(e.props.polygon).toBeUndefined(); expect(e.severity).toBe(3);
    expect(fire(rfs('Advice', 'Bush Fire', lithgow), thuNight)).toBeUndefined();
    expect(fire(rfs('Emergency Warning', 'Bush Fire', crescentHead), thuNight)).toBeUndefined();
  });
});

/** A Hazard Watch warning over a square of the given half-width in degrees. */
const hw = (centre: [number, number], half: number, o: Record<string, unknown> = {}) => ({
  type: 'Feature', geometry: { type: 'Polygon', coordinates: [[[centre[0] - half, centre[1] - half], [centre[0] + half, centre[1] - half], [centre[0] + half, centre[1] + half], [centre[0] - half, centre[1] + half], [centre[0] - half, centre[1] - half]]] },
  properties: { hw_id: 'https://hazardwatch.gov.au//alert/00fce289', hw_identifier: '00fce289', hw_sent: String(thuNight - 3600e3), hw_status: 'Actual', hw_msgtype: 'Alert', hw_event: 'Flash Flood', hw_certainty: 'Likely', hw_headline: 'Narrabeen Lagoon', hw_description: 'NSW SES is directing people in low lying areas to EVACUATE NOW.', hw_warninglevel: 'Emergency Warning', hw_calltoaction: 'Evacuate now', ...o },
});

describe.runIf(NSW)('NSW SES warnings', () => {
  it('gives the call to action first and keeps the Service\'s own words', () => {
    const e = warning(hw([151.29, -33.71], 0.02), thuNight)!;
    expect(e.title).toBe('Evacuate now: flash flood, Narrabeen Lagoon'); expect(e.kind).toBe('flood'); expect(e.severity).toBe(3); expect(e.detail).toBe('NSW SES is directing people in low lying areas to EVACUATE NOW.');
    expect(e.url).toBe('https://hazardwatch.gov.au/alert/00fce289'); expect(e.lat).toBeCloseTo(-33.71, 1); expect(e.t).toBe(thuNight - 3600e3); expect(layerOfEvent(e)?.id).toBe('weatheralerts');
  });
  it('keeps a warning whose area swallows the whole city', () => {
    const e = warning(hw([150.5, -33.0], 3, { hw_event: 'Storm', hw_warninglevel: 'Watch and Act', hw_calltoaction: 'Prepare now', hw_headline: 'Sydney Metropolitan and Illawarra' }), thuNight)!;
    expect(e.title).toBe('Prepare now: storm, Sydney Metropolitan and Illawarra'); expect(e.kind).toBe('weather-alert'); expect(e.severity).toBe(2); expect(e.lat).toBeUndefined();
  });
  it('drops warnings elsewhere and cancelled ones, and quietens a reduced threat', () => {
    expect(warning(hw([145.4, -30.1], 0.5), thuNight)).toBeUndefined();
    expect(warning(hw([151.29, -33.71], 0.02, { hw_msgtype: 'Cancel' }), thuNight)).toBeUndefined();
    const e = warning(hw([151.29, -33.71], 0.02, { hw_warninglevel: 'Advice', hw_calltoaction: 'Threat is reduced' }), thuNight)!; expect(e.severity).toBe(0); expect(e.props.state).toBeUndefined();
  });
});
