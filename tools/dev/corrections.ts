/**
 * Corrections alone, with no city behind them: for building something that writes them (docs/CORRECTIONS.md) without
 * baking a city or polling anyone's feeds. They are kept in memory and gone when it stops. The city's box is still
 * checked (CITY picks the city, sydney when unset).
 *
 *   npx tsx tools/dev/corrections.ts          # http://127.0.0.1:8799/api/corrections
 *   PORT=9000 CITY=melbourne npx tsx tools/dev/corrections.ts
 */
import { createServer } from 'node:http';
import { Corrections } from '../../server/src/core/corrections.ts';
import { CITY } from '../../shared/city.ts';

const corrections = new Corrections(':memory:', CITY.bounds);
const port = +(process.env.PORT ?? 8799);
createServer((req, res) => {
  const u = new URL(req.url ?? '/', 'http://x');
  corrections.handle(req, res, u).catch((e) => { console.error(e); if (!res.headersSent) res.writeHead(500); res.end(); });
}).listen(port, '127.0.0.1', () => console.log(`corrections to ${CITY.name}, in memory: http://127.0.0.1:${port}/api/corrections`));
