/** The data licence notice at /api/license, which About links to and every response carrying positions names in a Link header.
 *  Aircraft from adsb.lol are under the ODbL, so what this server makes of them is offered under it too. */
const ODBL = 'https://opendatacommons.org/licenses/odbl/1-0/', CODE = 'https://github.com/viv3ka/living-sydney';
const FEEDS = ['/api/snapshot', '/api/stream', '/api/near', '/api/history/block'];

/** Link header for a response that carries positions, relative to its own address, so it holds under a path such as /living/sydney/. */
export const licenseLink = (path: string) => (FEEDS.includes(path) ? `<${path.startsWith('/api/history/') ? '../' : ''}license>; rel="license"` : undefined);

/** Only a server kept to adsb.lol can offer its aircraft under the ODbL: otherwise they may be adsb.fi's, whose terms are personal. */
export const licenseNotice = (city: string, provider: string | undefined, historyHours: number) => `${city}: data licences

AIRCRAFT
${provider === 'adsb.lol' ? `Contains information from adsb.lol (https://adsb.lol), which is made available here under the Open Database License (ODbL) 1.0:
${ODBL}

This server's own aircraft data, live and past, is a database derived from adsb.lol's. It is offered under the same licence,
free of charge, as JSON:
  api/snapshot            everything now: the entries whose "source" is "aircraft"
  api/stream              the same, then each change as it comes
  api/near?lat=&lon=&r=   what is within r metres of a point
  api/history/block?b=    five minutes of the past ${historyHours} hours, where b is the Unix time in seconds divided by 300, rounded down:
                          the rows whose id begins "aircraft:"
Addresses are relative to this site's front page.

What was changed: only flights of known carriers are kept, so that private, police, medical and military aircraft are left
out; heights are converted to metres above sea level and speeds to metres a second; airline names, likely
routes (Virtual Radar Server standing data, CC0; OurAirports, public domain) and likely runways are added.
The code that does it: ${CODE}/tree/main/server/src/adapters/air` : `This server may take aircraft from adsb.fi (https://adsb.fi), whose data is for personal, non-commercial use, or from adsb.lol
(https://adsb.lol), whose data is under the Open Database License 1.0 (${ODBL}).
Because the two may be mixed, its aircraft data is not offered for reuse.`}

EVERYTHING ELSE
Trains, buses, ferries, ships, events and readings are separate datasets that travel in the same responses. Each keeps its
provider's own licence: see "license" for each source in api/sources, and ${CODE}/blob/main/DATA_LICENSES.md
`;
