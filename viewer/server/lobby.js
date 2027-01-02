// The way into a public room. Before the connection opens, the account has to be signed in, paid and not blocked.
import { who } from './accounts.js';
import { answer } from './page.js';
import { MOST } from './room.js';
import { allowed, live, sameOrigin } from './switch.js';

// Seats that nobody has seen for so many milliseconds are empty. Each room looks twice a minute.
const GONE = 90000;
const letters = () => Array.from(crypto.getRandomValues(new Uint8Array(8)), byte => 'abcdefghijkmnpqrstuvwxyz23456789'[byte % 32]).join('');
const room = (env, name) => env.ROOM.get(env.ROOM.idFromName('public ' + name), { locationHint: 'weur' });

export async function join(request, env) {
  if (request.headers.get('Upgrade') !== 'websocket') return answer(426);
  if (!sameOrigin(request)) return answer(403);
  const { user } = await who(request, env);
  if (!user) return answer(401);
  const may = await env.DB.prepare(`SELECT ${allowed('?1', '?2')} AS may`).bind(user.id, live(env)).first('may');
  if (!may) return answer(403);

  // First the room of a friend, then the fullest ones with a place, and at last a new one.
  const wish = /^[a-z0-9]{8}$/.exec(new URL(request.url).searchParams.get('room') ?? '')?.[0];
  const { results } = await env.DB.prepare('SELECT room FROM seats WHERE seen > ? AND user <> ? GROUP BY room HAVING COUNT(*) < ? ORDER BY COUNT(*) DESC LIMIT 5')
    .bind(Date.now() - GONE, user.id, MOST).all();
  for (const name of new Set([wish, ...results.map(({ room }) => room), letters()].filter(Boolean))) {
    const ticket = crypto.randomUUID();
    const [{ results: [before] }] = await env.DB.batch([
      env.DB.prepare('SELECT room, ticket FROM seats WHERE user = ?').bind(user.id),
      env.DB.prepare('INSERT INTO seats (user, room, ticket, seen) VALUES (?1, ?2, ?3, ?4) ON CONFLICT (user) DO UPDATE SET room = ?2, ticket = ?3, seen = ?4').bind(user.id, name, ticket, Date.now())
    ]);
    // An account is in one room at a time. The room itself sees to a second tab in the same one.
    if (before && before.room !== name) await room(env, before.room).fetch('https://room/end?ticket=' + before.ticket);
    const query = new URLSearchParams({ user: user.id, ticket, room: name, ...wish && wish !== name && { full: 1 } });
    const response = await room(env, name).fetch(new Request('https://room/guest?' + query, request));
    if (response.status !== 409) return response;
  }
  return answer(503);
}
