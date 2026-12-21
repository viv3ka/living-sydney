import { describe, expect, it } from 'vitest';
import { MODELS, boxModel, cruiseModel, navyModel, tankerModel } from '../web/src/live/models.ts';

describe('cruise ships', () => {
  it('know their line by name, as AIS gives it', () => {
    expect(cruiseModel('Carnival Splendor')).toBe('cruise_carnival');
    expect(cruiseModel('CARNIVAL ADVENTURE')).toBe('cruise_carnivalgrand');
    expect(cruiseModel('Anthem Of The Seas')).toBe('cruise_royal');
    expect(cruiseModel('Crown Princess')).toBe('cruise_princess');
    expect(cruiseModel('Celebrity Edge')).toBe('cruise_edge');
    expect(cruiseModel('Celebrity Solstice')).toBe('cruise_celebrity');
    expect(cruiseModel('Queen Mary 2')).toBe('cruise_cunard');
    expect(cruiseModel('Noordam')).toBe('cruise_hal');
    expect(cruiseModel('Viking Orion')).toBe('cruise_small');
    expect(cruiseModel('Azamara Quest')).toBe('cruise_azamara');
  });
  it('fall back to a plain liner for a line they do not know, or no name', () => {
    expect(cruiseModel('Norwegian Spirit')).toBe('cruise');
    expect(cruiseModel('Cruise ship')).toBe('cruise');
    expect(cruiseModel(undefined)).toBe('cruise');
  });
  it('have a model for every line they name', () => {
    for (const n of ['Carnival Splendor', 'Carnival Encounter', 'Ovation Of The Seas', 'Royal Princess', 'Celebrity Apex', 'Queen Anne', 'Westerdam', 'Costa Serena', 'AIDAsol', 'Silver Moon', 'Azamara Pursuit', 'Arcadia'])
      expect(MODELS[cruiseModel(n)]).toBeDefined();
  });
});

describe('container ships', () => {
  it('know their line by name, and their build by length', () => {
    expect(boxModel('MSC Davao III', 299)).toBe('box_msc_mid');
    expect(boxModel('San Nicolas Maersk', 333)).toBe('box_maersk_big');
    expect(boxModel('CMA CGM Pelleas', 350)).toBe('box_cma_big');
    expect(boxModel('ANL Gippsland', 180)).toBe('box_cma_feeder');
    expect(boxModel('ONE San Diego', 300)).toBe('box_one_big');
    expect(boxModel('Ever Safety', 210)).toBe('box_evergreen_mid');
    expect(boxModel('OOCL Brisbane', 260)).toBe('box_cosco_mid');
    expect(boxModel('Berlin Express', 335)).toBe('box_hapag_big');
    expect(boxModel('Navios Indigo', 260)).toBe('box_generic_mid');
  });
  it('have a model for every one they name', () => {
    for (const [n, l] of [['MSC X', 150], ['Maersk Y', 250], ['Kota Lawa', 320], [undefined, undefined]] as const) expect(MODELS[boxModel(n, l)]).toBeDefined();
  });
});

describe('warships', () => {
  it('know the RAN\'s classes by name after HMAS, NUSHIP or WARSHIP, and by MMSI when the name is no help', () => {
    expect(navyModel('HMAS Hobart', '503000999', 147)).toBe('hobart');
    expect(navyModel('HMAS Sydney', undefined, 147)).toBe('hobart');
    expect(navyModel('Warship Toowoomba', '503115000', 118)).toBe('anzac');
    expect(navyModel('Australian Warship', '503778000', 231)).toBe('lhd');
    expect(navyModel('NUSHIP Pilbara', undefined, 80)).toBe('arafura');
    expect(navyModel('HMAS Choules', '503688000', 176)).toBe('choules');
  });
  it('draw anyone else\'s by size, and never take a foreign Sydney or Canberra for the RAN\'s', () => {
    expect(navyModel('US Warship', '369970225', 155)).toBe('warship');
    expect(navyModel('USS Canberra', '369970111', 127)).toBe('warship');
    expect(navyModel('Warship Canberra', '369970112', 257)).toBe('lhd');
    expect(navyModel('HMNZS Te Mana', '512000700', 118)).toBe('warship');
    expect(navyModel('Warship', undefined, 40)).toBe('patrol');
    expect(navyModel('Warship', undefined, 60)).toBe('arafura');
  });
  it('have a model for every one they name, and for the museum ships', () => {
    for (const k of ['hobart', 'anzac', 'lhd', 'choules', 'supply', 'arafura', 'warship', 'patrol', 'vampire', 'onslow', 'advance', 'barque']) expect(MODELS[k]).toBeDefined();
  });
});

describe('tankers', () => {
  it('know their operator by name, their build by length, and an LPG carrier by its name', () => {
    expect(tankerModel('STI Symphony', 250)).toBe('tank_sti_lr2');
    expect(tankerModel('Hafnia Exceed', 228)).toBe('tank_hafnia_lr1');
    expect(tankerModel('TORM SPLENDID', 183)).toBe('tank_torm_mr');
    expect(tankerModel('Golden Hachi', 126.8)).toBe('tank_golden_chem');
    expect(tankerModel('GasChem Homer', 99.9)).toBe('tank_generic_lpg');
    expect(tankerModel('Gas Kate', 96)).toBe('tank_generic_lpg');
    expect(tankerModel('ICS Allegiance', 92.7)).toBe('tank_generic_bunker');
    expect(tankerModel('Proteus Jessica', 250)).toBe('tank_generic_lr2');
  });
  it('have a model for every one they name', () => {
    for (const [n, l] of [['Maersk Cyprus', 183], ['Ardmore Gibraltar', 184], ['Nord Marlin', 250], ['Clipper Neptun', 100], [undefined, undefined]] as const) expect(MODELS[tankerModel(n, l)]).toBeDefined();
  });
});
