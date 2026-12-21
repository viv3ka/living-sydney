import { createHash, randomBytes } from 'node:crypto';
import { CITY } from '../../../../shared/city.ts';

/** Readsb record as served by adsb.fi / adsb.lol (only the fields we touch). */
export interface Ac {
  hex: string; type?: string; flight?: string; r?: string; t?: string; desc?: string; ownOp?: string; dbFlags?: number;
  category?: string; alt_baro?: number | 'ground'; alt_geom?: number; gs?: number; track?: number; true_heading?: number; mag_heading?: number;
  baro_rate?: number; geom_rate?: number; squawk?: string; lat?: number; lon?: number; seen_pos?: number; nav_qnh?: number;
}

const GOV = new RegExp([
  'POLICE', 'SHERIFF', 'TROOPER', 'MARSHAL', 'STATE OF ', 'COMMONWEALTH OF', 'CITY OF', 'COUNTY OF', 'TOWN OF', 'DEPARTMENT OF', '\\bDEPT\\b',
  'HOMELAND', 'CUSTOMS', 'JUSTICE', 'FEDERAL (BUREAU|AVIATION|GOVERNMENT)', 'UNITED STATES', 'US (GOVERNMENT|ARMY|NAVY|AIR FORCE|COAST)',
  'NATIONAL GUARD', 'COAST GUARD', 'CIVIL AIR PATROL', 'DRUG ENFORCEMENT',
].join('|'), 'i');
const MEDICAL = new RegExp([
  'MED ?FLIGHT', 'LIFE ?(FLIGHT|LINE|LINK|STAR|NET|GUARD)', 'AIR ?(METHODS|MED|EVAC)', 'AMBULANCE', 'HOSPITAL', '\\bMEDICAL', 'MEDEVAC', 'MED-?TRANS',
  'REACH AIR', 'METRO AVIATION', 'HEALTH', 'RESCUE', 'DHART', 'ANGEL FLIGHT',
  // Australia: Ambulance Victoria's helicopters (Babcock) and the Royal Flying Doctor Service
  'BABCOCK', 'FLYING DOCTOR',
].join('|'), 'i');
const CALL = /^(MEDFLT|MEDEVAC|MEDIC|MDFLT|LIFE|LFLT|LN\d|BMF|MMF|DHART|DHRT|POLICE|TROOP|MSP\d|NYSP|CBP|OMAHA|EVAC|RESCUE|GUARD|ANGEL|NGF|AFLT|PAT\d|RCH|SAM\d|SPAR|VENUS|CNV)/;
/** Australia: Ambulance Victoria's helicopters (HM4, written HEMS 4), air ambulances (AM), the Flying Doctor (FD), rescue
 *  helicopters (RSCU), police (POL), the Air Force (ASY, "Aussie") and Pel-Air, which flies ambulance and Defence work. */
const CALL_AU = /^(HM\d|HEMS|AM\d|FD\d|RSCU|POL\d|ASY\d|PFY)/;
/** Registrations: the Victoria Police Air Wing's King Air (VH-PVE) and three AW139s (VH-PVO, PVQ, PVR), not the rest of VH-PV..
 *  (VH-PVF is a flying school's), and the Australian Defence Force's serials (A39-003). */
const REG_POLICE = /^VH-PV[EOQR]$/, REG_MILITARY = /^A\d{1,3}-\d{1,4}$/;

const HELI = /^(A109|A119|A139|A149|A169|A189|ALO[23]|AS3[235B]|AS50|AS55|AS65|B06|B06T|B105|B212|B222|B230|B407|B412|B427|B429|B430|B47[GJ]|B505|BK17|CDUS|CH47|EC\d\d|EN28|EN48|EXPL|G2CA|GAZL|H47|H500|H60|H64|HU50|K126|KMAX|LAMA|LYNX|MD52|MD60|NH90|PUMA|R22|R44|R66|S61|S64|S65|S70|S76|S92|UH1|UH1Y|V22)$/;
/** Not an aircraft at all: a transmitter fixed on a tower (type TWR, as on Sydney Tower, or GND), or what ADS-B's emitter
 *  category says is a vehicle on the ground or an obstacle (C1 to C7). One was drawn as an airliner parked in a city street. */
export const notAircraft = (a: Ac) => a.t === 'TWR' || a.t === 'GND' || (!!a.category && /^C[1-7]$/.test(a.category));
export const isHeli = (a: Ac) => a.category === 'A7' || (!!a.t && HELI.test(a.t));

/** Why this aircraft must not be shown, or undefined if it may be. Bits: 1 military, 4 PIA, 8 LADD. */
export function withhold(a: Ac): string | undefined {
  if ((a.dbFlags ?? 0) & (1 | 4 | 8)) return 'flag';
  if (a.hex.startsWith('~') || a.type?.startsWith('tisb_other') || a.type?.startsWith('tisb_track')) return 'anonymous';
  // US military block; not every record carries the flag
  if (parseInt(a.hex, 16) >= 0xadf7c8 && parseInt(a.hex, 16) <= 0xafffff) return 'military';
  if (a.r && REG_MILITARY.test(a.r)) return 'military';
  if (a.r && REG_POLICE.test(a.r)) return 'government';
  if (a.category?.startsWith('C')) return 'surface';
  const own = a.ownOp ?? '', call = a.flight?.trim() ?? '';
  if (GOV.test(own)) return 'government';
  if (MEDICAL.test(own) || CALL.test(call) || CALL_AU.test(call)) return 'medical';
  // Most rotorcraft over Boston are police, medical or news: without an owner on record we cannot tell, so we do not show them.
  if (isHeli(a) && !own) return 'unknown rotorcraft';
  return undefined;
}

/** Airline or fractional-fleet style callsign (JBU68), as opposed to a registration. */
export const AIRLINE = /^([A-Z]{3})(\d{1,4}[A-Z]{0,2})$/;
/** Scheduled and cargo carriers that serve the city's airport (`carriers` in shared/cities/<id>.json): the only ones shown when a
 *  source lacks owner and privacy data. */
export const CARRIERS = new Set(CITY.carriers ?? []);
/** A listed carrier's flight, by its callsign: all that may be shown from a source with no owner or privacy data. */
export const carrierFlight = (a: Ac) => { const call = a.flight?.trim() ?? ''; return AIRLINE.test(call) && CARRIERS.has(call.slice(0, 3)); };

/** Private aircraft get a salted id so neither the registration nor the ICAO address is published. */
const salt = randomBytes(16);
export const privateId = (hex: string) => createHash('sha256').update(salt).update(hex).digest('hex').slice(0, 10);
