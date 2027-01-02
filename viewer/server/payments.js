// One payment opens playing together for good. Stripe takes the money on its own page, and its signed messages say what became
// of it. Each message only makes the server read the payment at Stripe again, so a second one or a late one does no harm.
import Stripe from 'stripe';
import { PRICE } from '../src/guests.js';
import { answer } from './page.js';
import { live } from './switch.js';

// The price at Stripe has to agree with PRICE. TAX is its code for software for personal use.
const TAX = 'txcd_10103000', OFFER = 'play-together-1';
const EVENTS = ['checkout.session.completed', 'checkout.session.async_payment_succeeded', 'checkout.session.async_payment_failed', 'checkout.session.expired',
  'charge.refunded', 'refund.created', 'refund.updated', 'refund.failed',
  'charge.dispute.created', 'charge.dispute.updated', 'charge.dispute.closed', 'charge.dispute.funds_reinstated'];
const idOf = value => typeof value === 'string' ? value : value?.id;

// The key has to fit the mode, so that a test never takes real money.
const keyed = env => new RegExp(`^(sk|rk)_${live(env) ? 'live' : 'test'}_`).test(env.STRIPE_SECRET_KEY) && /^whsec_/.test(env.STRIPE_WEBHOOK_SECRET);
export const selling = env => keyed(env) && /^price_/.test(env.STRIPE_PRICE);
const client = env => env.STRIPE ?? new Stripe(env.STRIPE_SECRET_KEY, { httpClient: Stripe.createFetchHttpClient(), timeout: 10000, maxNetworkRetries: 1 });
const failed = (what, error) => console.error(what, error.type ?? error.name, error.code ?? error.message);

export async function checkout(request, env, user, { paid, blocked }, back) {
  if (!selling(env)) return answer(503);
  if (blocked) return answer(403);
  if (paid) return answer(409);
  // Two tabs, or a second try, get the page that is already open.
  const open = () => env.DB.prepare('SELECT url FROM checkouts WHERE user = ? AND ends > ?').bind(user, Date.now()).first();
  const before = await open();
  if (before) return Response.json(before);
  try {
    const stripe = client(env), price = await stripe.prices.retrieve(env.STRIPE_PRICE, { expand: ['product'] });
    if (!price.active || price.currency !== 'gbp' || price.unit_amount !== PRICE || price.type !== 'one_time' || price.tax_behavior !== 'inclusive' || idOf(price.product.tax_code) !== TAX)
      throw new Error('The price at Stripe is not the one in payments.js');
    const metadata = { london_offer: OFFER, london_user: user };
    const session = await stripe.checkout.sessions.create({
      mode: 'payment', managed_payments: { enabled: true }, line_items: [{ price: env.STRIPE_PRICE, quantity: 1 }], client_reference_id: user, metadata,
      payment_intent_data: { metadata }, success_url: back('paid'), cancel_url: back('unpaid')
    });
    const mine = await env.DB.prepare(`INSERT INTO checkouts (user, session, url, ends) VALUES (?1, ?2, ?3, ?4)
      ON CONFLICT (user) DO UPDATE SET session = ?2, url = ?3, ends = ?4 WHERE ends <= ?5 RETURNING url`)
      .bind(user, session.id, session.url, session.expires_at * 1000, Date.now()).first();
    if (mine) return Response.json(mine);
    // Another tab was faster.
    await stripe.checkout.sessions.expire(session.id);
    return Response.json(await open());
  } catch (error) {
    failed('No checkout', error);
    return answer(502);
  }
}

// Close the page of Stripe that somebody may still have open. Return false if it may just have taken money.
export async function cancel(env, user) {
  const row = await env.DB.prepare('SELECT session FROM checkouts WHERE user = ? AND ends > ?').bind(user, Date.now()).first();
  if (!row) return true;
  try {
    await client(env).checkout.sessions.expire(row.session);
    return true;
  } catch (error) {
    failed('The checkout stays open', error);
    return false;
  }
}

// Read a payment at Stripe and write down whether it opens the rooms.
async function settle(env, stripe, id) {
  const { data: [session] } = await stripe.checkout.sessions.list({ payment_intent: id, limit: 1, expand: ['data.line_items'] });
  // The same account at Stripe can sell other things too.
  if (session?.metadata?.london_offer !== OFFER) return;
  const user = session.metadata.london_user, items = session.line_items?.data ?? [], mode = live(env);
  if (!await env.DB.prepare('SELECT 1 FROM user WHERE id = ?').bind(user).first()) return console.error('A payment without an account', id);
  // Of two messages at once, the one that began to read later knows more, and only that one writes.
  const { turn } = await env.DB.prepare('INSERT INTO payments (id, user, live) VALUES (?, ?, ?) ON CONFLICT (id) DO UPDATE SET turn = turn + 1 RETURNING turn').bind(id, user, mode).first();
  const [intent, disputes] = await Promise.all([stripe.paymentIntents.retrieve(id, { expand: ['latest_charge'] }), stripe.disputes.list({ payment_intent: id, limit: 100 })]);
  const charge = intent.latest_charge, right = session.client_reference_id === user && session.livemode === Boolean(mode) && session.amount_total === PRICE && session.currency === 'gbp' &&
    items.length === 1 && items[0].quantity === 1 && intent.status === 'succeeded' && intent.amount_received === PRICE && intent.currency === 'gbp' && charge?.paid && charge.captured;
  // While a bank has the money back, and after it kept it, the rooms are closed. An inquiry takes no money yet.
  const disputed = disputes.data.some(({ status }) => status !== 'won' && !status.startsWith('warning_'));
  const open = right && charge.amount_refunded < PRICE && !disputed;
  await env.DB.batch([
    env.DB.prepare('UPDATE payments SET open = ? WHERE id = ? AND turn = ?').bind(open ? 1 : 0, id, turn),
    env.DB.prepare('DELETE FROM checkouts WHERE session = ?').bind(session.id)
  ]);
}

export async function webhook(request, env) {
  if (request.method !== 'POST') return answer(405);
  if (!keyed(env)) return answer(503);
  if (!(Number(request.headers.get('Content-Length')) <= 262144)) return answer(413);
  const stripe = client(env);
  let event;
  try {
    event = await stripe.webhooks.constructEventAsync(await request.text(), request.headers.get('Stripe-Signature') ?? '', env.STRIPE_WEBHOOK_SECRET, 300, Stripe.createSubtleCryptoProvider());
  } catch {
    return answer(400);
  }
  if (event.livemode !== Boolean(live(env))) return answer(400);
  if (!EVENTS.includes(event.type)) return answer(204);
  const { object } = event.data;
  try {
    if (/expired|async_payment_failed/.test(event.type)) await env.DB.prepare('DELETE FROM checkouts WHERE session = ?').bind(object.id).run();
    else {
      const id = idOf(object.payment_intent) ?? (object.charge && idOf((await stripe.charges.retrieve(idOf(object.charge))).payment_intent));
      if (id) await settle(env, stripe, id);
    }
  } catch (error) {
    failed('A message from Stripe has to come again', error);
    return answer(503);
  }
  return answer(204);
}
