import { SOURCES } from '../src/sources.js';

// Where people go, and from which site they come. src/visits.js sends what one page counted, and this adds it to the totals of the day. Nothing else is kept.
const WAYS = ['walk', 'cycle', 'drive', 'fly', 'tube', 'look'];
// The cells of the map, the most that a page can send, and the most of each number for one square.
const COLUMNS = 35, ROWS = 23, BYTES = 20000, STARTS = 20, VISITS = 100, SECONDS = 3600;
const today = () => new Date().toISOString().slice(0, 10);
const answer = status => new Response(null, { status });
const number = (value, most) => Number.isInteger(value) && value >= 0 ? Math.min(value, most) : undefined;

function check([square, way, starts, visits, seconds]) {
  const [, column, row] = /^(\d{1,2})_(\d{1,2})$/.exec(square) ?? [];
  if (!(column < COLUMNS && row < ROWS) || !WAYS.includes(way)) return;
  const counts = [number(starts, STARTS), number(visits, VISITS), number(seconds, SECONDS)];
  return counts.includes(undefined) ? undefined : [Number(column) + '_' + Number(row), way, ...counts];
}

export async function count(request, env) {
  if (request.method !== 'POST') return answer(405);
  if (request.headers.get('Origin') !== new URL(request.url).origin) return answer(403);
  // The limiter forgets the address after a minute. Nothing else sees it.
  const { success } = await env.VISITS_LIMIT.limit({ key: request.headers.get('CF-Connecting-IP') ?? '' });
  if (!success) return answer(429);
  const size = Number(request.headers.get('Content-Length'));
  if (!(size > 0 && size <= BYTES)) return answer(400);
  const sent = await request.json().catch(() => null);
  if (SOURCES.includes(sent)) {
    await env.DB.prepare('INSERT INTO sources (day, source, visits) VALUES (?, ?, 1) ON CONFLICT (day, source) DO UPDATE SET visits = visits + 1').bind(today(), sent).run();
    return answer(204);
  }
  const rows = Array.isArray(sent) ? sent.map(row => Array.isArray(row) ? check(row) : undefined) : [];
  // Each square and way once.
  if (!rows.length || rows.includes(undefined) || new Set(rows.map(([square, way]) => square + way)).size < rows.length) return answer(400);
  await env.DB.prepare(`INSERT INTO visits (day, square, way, starts, visits, seconds)
    SELECT ?, value->>0, value->>1, value->>2, value->>3, value->>4 FROM json_each(?) WHERE true
    ON CONFLICT (day, square, way) DO UPDATE SET starts = starts + excluded.starts, visits = visits + excluded.visits, seconds = seconds + excluded.seconds`)
    .bind(today(), JSON.stringify(rows)).run();
  return answer(204);
}
