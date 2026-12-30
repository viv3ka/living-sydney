/** Sources this server may no longer use or show, because their publisher asked: WITHDRAW_SOURCES, exact ids with commas between
 *  them ("tramtracker-pids"). A withdrawn source is not called, and what is stored of it is not served: its cache, its vehicles
 *  in recorded frames, its events, readings and the sentences that rest on it (Db). It is left on disk, so taking the id out
 *  brings it back; server/src/purge.ts deletes it. Only an operator sets this. A source that is merely down is not withdrawn: it
 *  backs off, and what it last gave stays until it expires. DISABLE_ADAPTERS stops the calls alone, and leaves history as it was.
 *  A stored vehicle's source is what its id begins with ("tramtracker-pids:3020"), so an adapter's ids must carry its own id. */
export const withdrawnSources = (env: Record<string, string | undefined> = process.env): ReadonlySet<string> =>
  new Set((env.WITHDRAW_SOURCES ?? '').split(',').map((s) => s.trim()).filter(Boolean));
/** Whether an entity's id is one of these sources'. */
export const idFrom = (sources: ReadonlySet<string>, id: string) => sources.has(id.split(':', 1)[0]);
