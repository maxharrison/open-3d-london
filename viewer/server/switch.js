import { answer } from './page.js';

// Playing together in public is hidden until TOGETHER is "on" in wrangler.jsonc. Until then only a browser that has opened
// /account/preview?key=<PREVIEW_KEY> sees it. See README.md, Play together.
const COOKIE = 'preview';
export const ready = env => env.AUTH_SECRET?.length >= 32;
export const sameOrigin = request => request.headers.get('Origin') === new URL(request.url).origin;

// Whether an account may play, as a condition for SQL. user is the column with the account, and live the place of a value.
export const allowed = (user, live) => `EXISTS (SELECT 1 FROM payments WHERE payments.user = ${user} AND open = 1 AND live = ${live}) AND NOT EXISTS (SELECT 1 FROM blocks WHERE person = ${user})`;
export const live = env => env.STRIPE_MODE === 'live' ? 1 : 0;

const hex = buffer => Array.from(new Uint8Array(buffer), byte => byte.toString(16).padStart(2, '0')).join('');
// Turn an address or a key into something that nobody can turn back without the secret of the server.
export async function hash(env, text) {
  const encode = new TextEncoder(), key = await crypto.subtle.importKey('raw', encode.encode(env.AUTH_SECRET), { name: 'HMAC', hash: 'SHA-256' }, false, ['sign']);
  return hex(await crypto.subtle.sign('HMAC', key, encode.encode(text)));
}

export async function shown(request, env) {
  if (!ready(env)) return false;
  if (env.TOGETHER === 'on') return true;
  const [, sent] = new RegExp(`(?:^|; )${COOKIE}=([0-9a-f]{64})(?:;|$)`).exec(request.headers.get('Cookie') ?? '') ?? [];
  return Boolean(sent && env.PREVIEW_KEY) && sent === await hash(env, 'preview ' + env.PREVIEW_KEY);
}

export async function preview(request, env) {
  const key = new URL(request.url).searchParams.get('key');
  // Hashes of both, so that the time of the comparison says nothing about the key.
  if (!ready(env) || !env.PREVIEW_KEY || !key || await hash(env, 'preview ' + key) !== await hash(env, 'preview ' + env.PREVIEW_KEY)) return answer(404);
  return new Response(null, { status: 303, headers: {
    Location: '/', 'Cache-Control': 'no-store', 'Referrer-Policy': 'no-referrer',
    'Set-Cookie': `${COOKIE}=${await hash(env, 'preview ' + key)}; Path=/; Max-Age=2592000; HttpOnly; Secure; SameSite=Lax`
  } });
}
