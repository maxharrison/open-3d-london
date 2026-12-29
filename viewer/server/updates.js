// The list of people who want updates by email. Cloudflare runs this for /updates, /visits and /play only, and serves all else as files.
import { CONSENT } from '../src/consent.js';
import { play } from './room.js';
import { count } from './visits.js';

export { Room } from './room.js';

const page = (title, rest) => new Response(`<!doctype html>
<html lang="en-GB">
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="robots" content="noindex">
<title>${title} · Open 3D London</title>
<style>
  body { margin: 20vh auto; max-width: 420px; padding: 0 24px; background: #12212b; color: #fff; font: 17px/1.5 system-ui; }
  h1 { font-size: 27px; }
  a { color: inherit; }
  button { padding: 10px 20px; border: 0; border-radius: 9px; background: #f4f3ea; color: #101a20; font: 600 17px system-ui; cursor: pointer; }
</style>
<h1>${title}</h1>
${rest}
<p><a href="/">Open 3D London</a></p>`, { headers: {
  'Content-Type': 'text/html; charset=utf-8',
  'Cache-Control': 'no-store',
  'Content-Security-Policy': "default-src 'none'; style-src 'unsafe-inline'; form-action 'self'; base-uri 'none'; frame-ancestors 'none'",
  // The address of this page holds the token.
  'Referrer-Policy': 'same-origin',
  'X-Content-Type-Options': 'nosniff'
} });
const answer = status => new Response(null, { status });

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
  fetch(request, env) {
    const { pathname } = new URL(request.url);
    if (pathname === '/updates/leave') return leave(request, env);
    if (pathname === '/visits') return count(request, env);
    if (pathname === '/play') return play(request, env);
    if (pathname !== '/updates') return answer(404);
    return request.method === 'POST' ? join(request, env) : answer(405);
  }
};
