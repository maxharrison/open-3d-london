// The list of people who want updates by email, and the way to all else that runs on the server. Cloudflare runs this for /updates, /visits,
// /play and /account only, and serves all else as files.
import { CONSENT } from '../src/consent.js';
import { tidy } from './tidy.js';
import { answer, page } from './page.js';
import { play } from './room.js';
import { preview, shown } from './switch.js';
import { count } from './visits.js';

export { Room } from './room.js';

async function join(request, env) {
  if (request.headers.get('Origin') !== new URL(request.url).origin) return answer(403);
  // The limiter forgets the address after a minute. Nothing else sees it.
  const { success } = await env.LIMIT.limit({ key: request.headers.get('CF-Connecting-IP') ?? '' });
  if (!success) return answer(429);
  if (request.headers.get('Content-Length') > 2000) return answer(400);
  const form = await request.formData().catch(() => new FormData());
  // Only a program fills in the field that nobody sees. Let it think that it worked.
  if (form.get('website')) return answer(204);
  const email = String(form.get('email') ?? '').trim().toLowerCase(), consent = String(form.get('consent'));
  if (email.length > 254 || !/^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(email) || !Object.hasOwn(CONSENT, consent)) return answer(400);
  // The answer for a known address is the same, so that nobody can find out who is on the list.
  await env.DB.prepare(`INSERT INTO updates (email, multiplayer, time, consent, token) VALUES (?, ?, ?, ?, ?)
    ON CONFLICT (email) DO UPDATE SET multiplayer = excluded.multiplayer`)
    .bind(email, form.has('multiplayer') ? 1 : 0, new Date().toISOString(), Number(consent), crypto.randomUUID()).run();
  return answer(204);
}

// Mail programs open links to check them, so only the button deletes. They may also send the POST themselves, for their own
// button to unsubscribe, so it needs no Origin.
async function leave(request, env) {
  if (request.method === 'GET') return page('Leave the list?', '<p>This deletes your email address from the list for updates.</p><form method="post"><button>Delete my address</button></form>');
  if (request.method !== 'POST') return answer(405);
  await env.DB.prepare('DELETE FROM updates WHERE token = ?').bind(new URL(request.url).searchParams.get('token') ?? '').run();
  return page('You have left the list', '<p>Your email address is no longer on it.</p>');
}

export default {
  async fetch(request, env) {
    const { pathname, searchParams } = new URL(request.url);
    if (pathname === '/updates/leave') return leave(request, env);
    if (pathname === '/visits') return count(request, env);
    if (pathname === '/play' && searchParams.has('key')) return play(request, env);
    if (pathname === '/account/preview') return preview(request, env);
    // Better Auth and Stripe are large, so they load only for whoever needs them. A refund counts while all is hidden too.
    if (pathname === '/account/stripe') return (await import('./payments.js')).webhook(request, env);
    if (pathname === '/play' || pathname === '/account' || pathname.startsWith('/account/')) {
      // Without a message in the console of a page that only asks whether there is something to show.
      if (!await shown(request, env)) return answer(pathname === '/account' ? 204 : 403);
      return pathname === '/play' ? (await import('./lobby.js')).join(request, env) : (await import('./accounts.js')).account(request, env);
    }
    if (pathname !== '/updates') return answer(404);
    return request.method === 'POST' ? join(request, env) : answer(405);
  },
  // Once a night, as wrangler.jsonc says.
  scheduled: (event, env) => tidy(env)
};
