import { cityDate, cityTime, defineAdapter, xmlAll, xmlText } from '../../core/adapter.ts';
import type { CityEvent } from '../../../../shared/model.ts';
import { setting } from '../../../../shared/city.ts';

const MIN = 60e3, HOUR = 60 * MIN;
const PAGE = 'https://www.cfa.vic.gov.au/warnings-restrictions/total-fire-bans-and-ratings', ATTR = '© Country Fire Authority, CC BY 3.0 AU';
const MONTHS = ['january', 'february', 'march', 'april', 'may', 'june', 'july', 'august', 'september', 'october', 'november', 'december'];
const RATING: Record<string, [string, 0 | 1 | 2 | 3]> = { 'NO RATING': ['no rating', 0], 'NO FORECAST': ['no rating', 0], MODERATE: ['moderate', 0], HIGH: ['high', 0], EXTREME: ['extreme', 2], CATASTROPHIC: ['catastrophic', 3] };
const unescape = (s: string) => s.replace(/&lt;/g, '<').replace(/&gt;/g, '>').replace(/&quot;/g, '"').replace(/&#39;|&apos;/g, "'").replace(/&amp;/g, '&');
/** "Friday, 04 December 2026" → "2026-12-04". */
const isoDay = (s: string) => { const m = /(\d{1,2})\s+([a-z]+)\s+(\d{4})/i.exec(s), mo = m ? MONTHS.indexOf(m[2].toLowerCase()) : -1; return m && mo >= 0 ? `${m[3]}-${String(mo + 1).padStart(2, '0')}-${m[1].padStart(2, '0')}` : ''; };

export interface Day { date: string; ban: boolean; banText: string; rating: string; level: 0 | 1 | 2 | 3; issued?: number }
/**
 * One day of CFA's forecast file for one fire district: whether it is a day of total fire ban there, and the fire danger rating,
 * in CFA's words (lower case). The file lists every district twice, bans first and ratings after "Fire Danger Ratings".
 */
export function day(item: string, district: string): Day | undefined {
  const date = isoDay(xmlText(item, 'title')), html = unescape(xmlText(item, 'description')); if (!date || !html) return;
  const cut = html.search(/Fire Danger Ratings/i), bans = cut >= 0 ? html.slice(0, cut) : html, ratings = cut >= 0 ? html.slice(cut) : '';
  const line = (s: string) => { const m = new RegExp(`(?:^|>)\\s*${district.replace(/[.*+?^${}()|[\]\\]/g, '\\$&')}:\\s*([^<]+)`, 'i').exec(s); return m ? m[1].trim() : ''; };
  const banText = line(bans), raw = line(ratings).toUpperCase(), r = RATING[raw];
  const iss = /issued at:\s*\w+,\s*(\d{1,2}\s+[a-z]+\s+\d{4})\s+(\d{1,2}):(\d\d)\s*(AM|PM)?/i.exec(ratings), h = iss ? (+iss[2] % 12) + (/pm/i.test(iss[4] ?? '') ? 12 : 0) : 0;
  // "05:30 AM", and in the afternoon "16:00 PM": a 24-hour clock that sometimes carries a 12-hour marker
  return { date, ban: /^yes\b/i.test(banText), banText, rating: r?.[0] ?? raw.toLowerCase(), level: r?.[1] ?? 0, issued: iss ? cityTime(`${isoDay(iss[1])} ${String(h).padStart(2, '0')}:${iss[3]}`) : undefined };
}

/** The reading and the events for today and tomorrow, in the shapes the Rural Fire Service's feed gives Sydney. */
export function danger(xml: string, district: string, now: number): { reading: Record<string, unknown>; events: CityEvent[]; t: number } {
  const days = xmlAll(xml, 'item').map((i) => day(i.inner, district)).filter((d): d is Day => !!d), today = days.find((d) => d.date === cityDate(now)), tomorrow = days.find((d) => d.date === cityDate(now + 864e5));
  if (!today) throw new Error(`CFA fire danger: no forecast for ${cityDate(now)}`);
  if (!today.banText && !today.rating) throw new Error(`CFA fire danger: district ${district} not found`);
  const t = today.issued ?? now, ev: CityEvent[] = [], area = `the ${district} fire district`;
  const add = (id: string, title: string, detail: string, severity: 0 | 1 | 2 | 3) => ev.push({ id: `cfa-fire-danger:${id}`, kind: 'emergency-alert', source: 'cfa-fire-danger', title, detail, t, severity, basis: 'estimated', url: PAGE, expires: now + HOUR, props: { district, attribution: ATTR } });
  const cap = (s: string) => s[0].toUpperCase() + s.slice(1);
  if (today.ban) add(`ban-${today.date}`, `Total fire ban today in ${area}`, `No fires may be lit in the open. Fire danger rating: ${today.rating || 'not given'}.`, 2);
  if (tomorrow?.ban) add(`ban-${tomorrow.date}`, `Total fire ban declared for tomorrow in ${area}`, `No fires may be lit in the open tomorrow. Tomorrow’s fire danger rating: ${tomorrow.rating || 'not given'}.`, 1);
  if (today.level >= 2) add(`rating-${today.date}`, `${cap(today.rating)} fire danger today in ${area}`, 'The Country Fire Authority’s rating for the district.', today.level);
  if (tomorrow && tomorrow.level >= 2) add(`rating-${tomorrow.date}`, `${cap(tomorrow.rating)} fire danger forecast for tomorrow in ${area}`, 'The Country Fire Authority’s rating for the district.', 1);
  return { reading: { district, today: today.rating, tomorrow: tomorrow?.rating, banToday: today.ban, banTomorrow: !!tomorrow?.ban }, events: ev, t };
}

/**
 * The Country Fire Authority's fire danger ratings and total fire bans for the city's fire district (`fireDistrict`), today and
 * tomorrow, from CFA's forecast file. CFA lists the file on data.gov.au under CC BY 3.0 AU; its own feeds page adds that the
 * links back to CFA be shown, so every event links to CFA's page, and the ratings are quoted, not reworded. The rating is kept
 * as a reading; it becomes an event at Extreme or Catastrophic, and so does a total fire ban. Its time is the Bureau of
 * Meteorology forecast the rating was made from.
 */
export default defineAdapter({
  id: 'cfa-fire-danger', where: 'AU-VIC',
  intervalMs: 30 * MIN,
  async poll(ctx) {
    const district = setting('fireDistrict'), now = Date.now();
    const { reading, events, t } = danger(await ctx.text('https://www.cfa.vic.gov.au/cfa/rssfeed/tfbfdrforecast_rss.xml', { timeoutMs: 30000 }), district, now);
    if (now - t > 30 * HOUR) throw new Error(`CFA fire danger: the forecast was issued ${Math.round((now - t) / HOUR)} h ago`);
    ctx.env('fireDanger', reading, t, 'estimated');
    ctx.setEvents(events);
  },
});
