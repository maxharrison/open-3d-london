// Accounts for people who play together: sign in with a link in an email, sign out, and delete everything. Only
// src/play/play.js asks for them. The routes of Better Auth itself are not open to anybody.
import { betterAuth } from 'better-auth';
import { magicLink } from 'better-auth/plugins/magic-link';
import { answer, page } from './page.js';
import { cancel, checkout, selling } from './payments.js';
import { hash, live, sameOrigin } from './switch.js';

// A link works for so many minutes and a sign-in for so many days. Then the most emails a day to one address and from one IP
// address, and the seconds between two to the same address. EMAILS_A_DAY in wrangler.jsonc is for all together.
const MINUTES = 5, DAYS = 30, TO_ONE = 5, FROM_ONE = 15, REST = 60;
const DAY = 864e5;
const json = (value, headers = []) => Response.json(value, { headers: [['Cache-Control', 'no-store'], ...headers] });
const today = () => new Date().toISOString().slice(0, 10);

// The one place that sends email.
function send(env, to, subject, text) {
  return env.EMAIL.send({ from: { email: env.EMAIL_FROM, name: 'Open 3D London' }, to, subject, text });
}

const auth = (request, env, deliver) => betterAuth({
  appName: 'Open 3D London',
  baseURL: new URL(request.url).origin,
  basePath: '/account',
  database: env.DB,
  secret: env.AUTH_SECRET,
  logger: { disabled: true },
  telemetry: { enabled: false },
  rateLimit: { enabled: false },
  session: { expiresIn: DAYS * 86400 },
  advanced: { cookiePrefix: 'london', ipAddress: { disableIpTracking: true } },
  // Keep neither the IP address nor the browser of anybody.
  databaseHooks: {
    session: { create: { before: async session => ({ data: { ...session, ipAddress: null, userAgent: null } }) } },
    // Whoever was blocked and deleted the account stays blocked.
    user: { create: { after: async ({ id, email }) => {
      await env.DB.prepare('INSERT OR IGNORE INTO blocks (person, time) SELECT ?, time FROM blocks WHERE person = ?').bind(id, await hash(env, 'email ' + email)).run();
    } } }
  },
  plugins: [magicLink({ expiresIn: MINUTES * 60, storeToken: 'hashed', sendMagicLink: deliver })]
});

// Who sends this, or nothing. fresh are the headers that keep somebody signed in who comes often.
export async function who(request, env) {
  if (!/london\.session_token=/.test(request.headers.get('Cookie') ?? '')) return {};
  const { response, headers } = await auth(request, env).api.getSession({ headers: request.headers, returnHeaders: true });
  return { user: response?.user, fresh: headers };
}
const cookies = headers => (headers?.getSetCookie() ?? []).map(line => ['Set-Cookie', line]);

export const standing = (env, user) => env.DB.prepare(`SELECT EXISTS (SELECT 1 FROM payments WHERE user = ?1 AND open = 1 AND live = ?2) AS paid,
  EXISTS (SELECT 1 FROM blocks WHERE person = ?1) AS blocked, EXISTS (SELECT 1 FROM hides WHERE user = ?1) AS hides`).bind(user, live(env)).first();

// The room and the place that somebody had in the address. They travel through the email and through Stripe.
export function backTo(state, { room, at } = {}) {
  const query = new URLSearchParams({ together: state });
  if (/^[a-z0-9]{8}$/.test(room)) query.set('room', room);
  return `/?${query}` + (/^(walk|cycle|drive)(,-?\d{1,7}(\.\d)?){4,5}$/.test(at) ? '#' + at : '');
}

// All of one network that an IPv6 address belongs to counts as one.
function network(ip) {
  if (!ip.includes(':')) return ip;
  const [head, tail] = ip.split('::').map(part => part.split(':').filter(Boolean));
  return (tail ? [...head, ...Array(Math.max(0, 8 - head.length - tail.length)).fill('0'), ...tail] : head).slice(0, 4).join(':');
}
async function mayEmail(env, email, ip) {
  const now = Date.now(), all = Number(env.EMAILS_A_DAY) || 0;
  // The last one counts for everybody, so whoever reaches a limit of their own does not use it up.
  for (const [person, most, rest] of [[await hash(env, 'email ' + email), TO_ONE, REST], [await hash(env, 'ip ' + network(ip)), FROM_ONE, 0], ['all', all, 0]]) {
    const row = most > 0 && await env.DB.prepare(`INSERT INTO emails (day, person, sent, last) VALUES (?1, ?2, 1, ?3)
      ON CONFLICT (day, person) DO UPDATE SET sent = sent + 1, last = ?3 WHERE sent < ?4 AND last <= ?3 - ?5 RETURNING sent`)
      .bind(today(), person, now, most, rest * 1000).first();
    if (!row) return false;
  }
  return true;
}

async function link(request, env, { email, ...to }) {
  const ip = request.headers.get('CF-Connecting-IP') ?? '';
  // The limiter forgets the address after a minute.
  const { success } = await env.LIMIT.limit({ key: 'link ' + ip });
  if (!success) return answer(429);
  const address = String(email ?? '').trim().toLowerCase();
  if (address.length > 254 || !/^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(address)) return answer(400);
  if (!await mayEmail(env, address, ip)) return answer(429);
  const deliver = ({ token }) => {
    const url = new URL(backTo('in', to), request.url);
    url.pathname = '/account/enter';
    url.searchParams.set('token', token);
    url.searchParams.delete('together');
    // The part after # does not reach the server.
    if (url.hash) url.searchParams.set('at', url.hash.slice(1));
    url.hash = '';
    return send(env, address, 'Sign in to Open 3D London', `Open this link to sign in to Open 3D London:\n\n${url}\n\nIt works once, for ${MINUTES} minutes. If you did not ask for it, ignore this email.`);
  };
  try {
    await auth(request, env, deliver).api.signInMagicLink({ body: { email: address }, headers: request.headers });
  } catch (error) {
    if (error.status === 'BAD_REQUEST') return answer(400);
    // The error of the email service has a code, and never log the address.
    console.error('The sign-in email did not go out', error.code ?? error.name);
    return answer(503);
  }
  // The same for a known and for a new address.
  return answer(204);
}

// Mail programs open links to check them, so only the button signs in.
const safe = text => String(text ?? '').replace(/[^\w.,-]/g, '');
function ask(url) {
  const field = name => `<input type="hidden" name="${name}" value="${safe(url.searchParams.get(name))}">`;
  return page('Sign in', `<form method="post" action="/account/enter">${['token', 'room', 'at'].map(field).join('')}<button>Sign in</button></form>
<p>This sets a cookie that keeps you signed in.</p>`);
}
async function enter(request, env) {
  const form = Object.fromEntries(await request.formData().catch(() => []));
  try {
    const { headers } = await auth(request, env).api.magicLinkVerify({ query: { token: safe(form.token) }, headers: request.headers, returnHeaders: true });
    return new Response(null, { status: 303, headers: [['Location', backTo('in', form)], ['Cache-Control', 'no-store'], ...cookies(headers)] });
  } catch (error) {
    // Better Auth sends people with a bad link away.
    if (error.status !== 'FOUND') throw error;
    return page('This link does not work any more', `<p>It works once, for ${MINUTES} minutes. Ask for a new one in the menu of the map, under <b>Play together</b>.</p>`);
  }
}

async function leave(request, env) {
  const { headers } = await auth(request, env).api.signOut({ headers: request.headers, returnHeaders: true });
  return new Response(null, { status: 204, headers: cookies(headers) });
}

async function remove(request, env, { id, email }) {
  // Nobody may pay for an account that is gone.
  if (!await cancel(env, id)) return answer(409);
  const out = await leave(request, env), person = await hash(env, 'email ' + email);
  await env.DB.batch([
    env.DB.prepare('UPDATE OR REPLACE blocks SET person = ? WHERE person = ?').bind(person, id),
    env.DB.prepare(`DELETE FROM verification WHERE json_extract(value, '$.email') = ?`).bind(email),
    // All else of the account goes with it.
    env.DB.prepare('DELETE FROM user WHERE id = ?').bind(id)
  ]);
  return out;
}

export async function account(request, env) {
  const url = new URL(request.url), path = url.pathname.slice('/account'.length);
  if (request.method === 'GET') {
    if (path === '/enter') return ask(url);
    if (path) return answer(404);
    const { user, fresh } = await who(request, env), about = { test: !live(env), selling: selling(env) };
    if (!user) return json(about);
    const { paid, blocked, hides } = await standing(env, user.id);
    return json({ ...about, email: user.email, paid: Boolean(paid), blocked: Boolean(blocked), hides: Boolean(hides) }, cookies(fresh));
  }
  if (request.method !== 'POST') return answer(405);
  if (!sameOrigin(request)) return answer(403);
  if (!(Number(request.headers.get('Content-Length')) <= 2000)) return answer(400);
  if (path === '/enter') return enter(request, env);
  const sent = Object(await request.json().catch(() => undefined));
  if (path === '/link') return link(request, env, sent);
  const { user } = await who(request, env);
  if (!user) return answer(401);
  if (path === '/pay') return checkout(request, env, user.id, await standing(env, user.id), state => new URL(backTo(state, sent), request.url).href);
  if (path === '/leave') return leave(request, env);
  if (path === '/delete') return remove(request, env, user);
  if (path === '/unhide') {
    await env.DB.prepare('DELETE FROM hides WHERE user = ?').bind(user.id).run();
    return answer(204);
  }
  return answer(404);
}
