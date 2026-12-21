import { describe, expect, it } from 'vitest';
import { MODELS, cruiseModel } from '../web/src/live/models.ts';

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
