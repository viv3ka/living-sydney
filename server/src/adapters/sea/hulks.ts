import { defineAdapter } from '../../core/adapter.ts';
import type { Entity } from '../../../../shared/model.ts';
import { CITY } from '../../../../shared/city.ts';

/** Museum ships (shared/cities/<id>.json `hulks`): moored for good and off the air, so no AIS feed shows them. Each is drawn where
 *  it lies, as its own model, and opens its Wikidata record like any named ship. A city that lists none has no such source. */
const hulks = defineAdapter({
  id: 'hulks',
  intervalMs: 5 * 60e3, // nothing is fetched; a restart waits out what is left of this before it reads a ship's new berth
  async poll(ctx) {
    const list = CITY.hulks ?? []; if (!list.length) throw new Error('no museum ships are listed for this city');
    const now = Date.now();
    ctx.setEntities(list.map((h): Entity => ({
      id: 'hulks:' + h.id, kind: 'vessel', source: 'hulks', basis: 'observed', label: h.name, lat: h.lat, lon: h.lon, heading: h.heading, speed: 0, t: now,
      expires: now + 24 * 3600e3, props: { class: 'museum', type: h.type, status: 'Moored', model: h.model, length: h.length, wikidata: h.wikidata },
    })));
  },
});

export default [hulks];
