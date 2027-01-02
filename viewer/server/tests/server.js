// The server of the tests, and what people do with it.
import { createHmac } from 'node:crypto';
import { readFile, readdir } from 'node:fs/promises';
import { build } from 'esbuild';
import { Miniflare, convertV4MiniflareOptions } from 'miniflare';

export const SITE = 'https://map.example', HOOK = 'whsec_only_for_the_tests';
const here = new URL('.', import.meta.url).pathname;
let script;

export async function server(settings = {}, more = {}) {
  script ??= build({ entryPoints: [here + 'worker.js'], bundle: true, write: false, format: 'esm', platform: 'neutral', mainFields: ['module', 'main'],
    conditions: ['workerd', 'worker', 'browser'], external: ['cloudflare:workers', 'node:*'] }).then(({ outputFiles }) => outputFiles[0].text);
  const mf = new Miniflare(convertV4MiniflareOptions({
    script: await script, modules: true, compatibilityDate: '2026-12-01', compatibilityFlags: ['nodejs_compat'], d1Databases: ['DB'],
    durableObjects: { ROOM: { className: 'Room', useSQLite: true } },
    bindings: { TOGETHER: 'on', AUTH_SECRET: 'only-for-the-tests-0123456789abcdef', EMAIL_FROM: 'sign-in@map.example', EMAILS_A_DAY: '1000', STRIPE_MODE: 'test',
      STRIPE_SECRET_KEY: 'sk_test_fake', STRIPE_WEBHOOK_SECRET: HOOK, STRIPE_PRICE: 'price_fake', PLAY_KEY: 'secret', ...settings },
    ...more
  }));
  const DB = await mf.getD1Database('DB');
  for (const file of (await readdir(here + '../migrations')).sort())
    for (const line of (await readFile(here + '../migrations/' + file, 'utf8')).replace(/--.*$/gm, '').split(';')) if (line.trim()) await DB.prepare(line).run();

  const ask = (path, { body, cookie, headers, ...rest } = {}) => mf.dispatchFetch(SITE + path, { redirect: 'manual', ...body === undefined ? {} : { method: 'POST', body: typeof body === 'string' ? body : JSON.stringify(body) },
    headers: { Origin: SITE, 'CF-Connecting-IP': '192.0.2.1', ...cookie ? { Cookie: cookie } : {}, ...typeof body === 'string' ? { 'Content-Type': 'application/x-www-form-urlencoded' } : {}, ...headers }, ...rest });
  const fake = async body => (await ask('/fake', { body })).json();
  const about = async cookie => (await ask('/account', { cookie })).json();
  const cookieOf = response => response.headers.getSetCookie().map(line => line.split(';')[0]).join('; ');
  let count = 0;
  const me = {
    mf, DB, ask, fake, about, cookieOf,
    // Ask for a link, and return the address in the email.
    async mail(email, to = {}) {
      const response = await ask('/account/link', { body: { email, ...to }, headers: { 'CF-Connecting-IP': `198.51.${count >> 8}.${count++ & 255}` } });
      if (response.status !== 204) throw new Error('No email: ' + response.status);
      return new URL(/https:\S+/.exec((await fake()).mails.findLast(({ to }) => to === email).text)[0]);
    },
    enter: url => ask('/account/enter', { body: url.searchParams.toString() }),
    async person(email = `p${count}@example.com`) {
      const cookie = cookieOf(await me.enter(await me.mail(email)));
      return { email, cookie, id: await DB.prepare('SELECT id FROM user WHERE email = ?').bind(email).first('id') };
    },
    // A signed message from Stripe about a payment.
    hook(type, object, { secret = HOOK, time = Math.floor(Date.now() / 1000), live = false, change = '' } = {}) {
      const body = JSON.stringify({ id: 'evt_' + Math.random().toString(36).slice(2), type, livemode: live, data: { object } });
      const sign = createHmac('sha256', secret).update(`${time}.${body}`).digest('hex');
      return ask('/account/stripe', { body: body + change, headers: { Origin: '', 'Stripe-Signature': `t=${time},v1=${sign}` } });
    },
    // Change what Stripe knows about a payment.
    async payment(id, change) {
      await ask('/fake/payment', { body: { [id]: change } });
    },
    async pay(person, id = 'pi_' + person.id) {
      const { url } = await (await ask('/account/pay', { cookie: person.cookie, body: {} })).json();
      await me.payment(id, { session: url.split('/').at(-1), paid: 500 });
      const response = await me.hook('checkout.session.completed', { payment_intent: id });
      if (response.status !== 204) throw new Error('The payment failed: ' + response.status);
      return id;
    },
    async player(email) {
      const person = await me.person(email);
      await me.pay(person);
      return person;
    },
    // Go into a room. heard has all messages, and closed the code once it is over.
    async play(person, query = '', headers = {}) {
      const response = await ask('/play' + query, { cookie: person?.cookie, headers: { Upgrade: 'websocket', ...headers } });
      const socket = response.webSocket, seat = { status: response.status, heard: [], states: 0, socket };
      if (!socket) return seat;
      socket.addEventListener('message', ({ data }) => typeof data === 'string' ? seat.heard.push(JSON.parse(data)) : seat.states++);
      socket.addEventListener('close', ({ code }) => { seat.closed = code; });
      socket.accept();
      await until(() => seat.heard.length || seat.closed || query.includes('key'));
      return Object.assign(seat, seat.heard[0]);
    }
  };
  return me;
}

export async function until(test, seconds = 5) {
  for (const end = Date.now() + seconds * 1000; Date.now() < end;) {
    if (await test()) return true;
    await new Promise(done => setTimeout(done, 20));
  }
  return false;
}
