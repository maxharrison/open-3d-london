import assert from 'node:assert/strict';
import { after, before, test } from 'node:test';
import { server } from './server.js';

let s;
before(async () => { s = await server(); });
after(() => s.mf.dispose());
const paid = async person => (await s.about(person.cookie)).paid;
const start = person => s.ask('/account/pay', { cookie: person.cookie, body: {} });

test('one payment opens the rooms', async () => {
  const person = await s.person();
  assert.equal(await paid(person), false);
  assert.equal((await s.play(person)).status, 403);
  await s.pay(person);
  assert.equal(await paid(person), true);
  assert.equal((await s.play(person)).status, 101);
  // Nobody pays twice.
  assert.equal((await start(person)).status, 409);
  const { sessions } = await s.fake(), [params] = Object.values(sessions);
  assert.deepEqual(params.line_items, [{ price: 'price_fake', quantity: 1 }]);
  assert.equal(params.managed_payments.enabled, true);
  assert.equal(params.success_url, 'https://map.example/?together=paid');
  assert.ok(!JSON.stringify(params).includes(person.email));
});
test('without a sign-in nobody can pay', async () => assert.equal((await s.ask('/account/pay', { body: {} })).status, 401));
test('two tabs get the same page of Stripe', async () => {
  const person = await s.person(), pages = await Promise.all([1, 2, 3].map(async () => (await (await start(person)).json()).url));
  assert.equal(new Set(pages).size, 1);
  assert.equal((await (await start(person)).json()).url, pages[0]);
  const mine = Object.entries((await s.fake()).sessions).filter(([, { client_reference_id }]) => client_reference_id === person.id);
  assert.deepEqual(mine.filter(([, { status }]) => status === 'open').map(([id]) => 'https://checkout.stripe.com/c/pay/' + id), [pages[0]]);
  // After it has expired, there is a new one.
  await s.hook('checkout.session.expired', { id: pages[0].split('/').at(-1) });
  assert.notEqual((await (await start(person)).json()).url, pages[0]);
});
test('coming back from Stripe opens nothing by itself', async () => {
  const person = await s.person();
  await start(person);
  await s.ask('/?together=paid', { cookie: person.cookie });
  assert.equal(await paid(person), false);
});
test('only messages that Stripe has signed count', async () => {
  const person = await s.person(), { url } = await (await start(person)).json(), object = { payment_intent: 'pi_signed' };
  await s.payment('pi_signed', { session: url.split('/').at(-1), paid: 500 });
  for (const how of [{ secret: 'whsec_wrong' }, { change: ' ' }, { time: Math.floor(Date.now() / 1000) - 400 }, { live: true }]) assert.equal((await s.hook('checkout.session.completed', object, how)).status, 400, JSON.stringify(how));
  assert.equal((await s.ask('/account/stripe', { body: '{}' })).status, 400);
  assert.equal(await paid(person), false);
  assert.equal((await s.hook('checkout.session.completed', object)).status, 204);
  assert.equal(await paid(person), true);
});
test('the same message again does no harm', async () => {
  const person = await s.person(), id = await s.pay(person);
  for (const { status } of await Promise.all([1, 2, 3, 4].map(() => s.hook('checkout.session.completed', { payment_intent: id })))) assert.equal(status, 204);
  assert.equal(await s.DB.prepare('SELECT COUNT(*) AS n FROM payments WHERE user = ?').bind(person.id).first('n'), 1);
  assert.equal(await paid(person), true);
});
test('a refund closes the rooms, and an old message does not open them again', async () => {
  const person = await s.person(), id = await s.pay(person);
  await s.payment(id, { refunded: 100 });
  await s.hook('charge.refunded', { payment_intent: id });
  assert.equal(await paid(person), true, 'a part of the money');
  await s.payment(id, { refunded: 500 });
  await s.hook('charge.refunded', { payment_intent: id });
  assert.equal(await paid(person), false);
  await s.hook('checkout.session.completed', { payment_intent: id });
  assert.equal(await paid(person), false);
  // They may pay again.
  await s.pay(person, 'pi_second');
  assert.equal(await paid(person), true);
});
test('of two messages at once, the later news wins', async () => {
  const person = await s.person(), id = await s.pay(person);
  await s.payment(id, { slow: 400 });
  const old = s.hook('checkout.session.completed', { payment_intent: id });
  await new Promise(done => setTimeout(done, 150));
  await s.payment(id, { slow: 0, refunded: 500 });
  await s.hook('charge.refunded', { payment_intent: id });
  await old;
  assert.equal(await paid(person), false);
});
test('a dispute closes the rooms until it is won', async () => {
  const person = await s.person(), id = await s.pay(person);
  for (const [dispute, want] of [['warning_needs_response', true], ['needs_response', false], ['under_review', false], ['won', true], ['lost', false]]) {
    await s.payment(id, { dispute });
    // A message about a dispute can name only the charge.
    assert.equal((await s.hook('charge.dispute.updated', { charge: id.replace('pi_', 'ch_') })).status, 204);
    assert.equal(await paid(person), want, dispute);
  }
});
test('a payment that is not ours, not done or not right opens nothing', async () => {
  for (const [name, change] of Object.entries({
    other: { as: { metadata: {} } }, unpaid: { paid: 0 }, cheap: { as: { amount_total: 100 } }, currency: { as: { currency: 'usd' } }, owner: { as: { client_reference_id: 'somebody' } }, mode: { as: { livemode: true } }
  })) {
    const person = await s.person(), { url } = await (await start(person)).json(), id = 'pi_' + name;
    await s.payment(id, { session: url.split('/').at(-1), paid: 500, ...change });
    assert.equal((await s.hook('checkout.session.completed', { payment_intent: id })).status, 204, name);
    assert.equal(await paid(person), false, name);
  }
});
test('while Stripe is away, the message comes again', async () => {
  const person = await s.person(), { url } = await (await start(person)).json();
  await s.payment('pi_away', { session: url.split('/').at(-1), paid: 500 });
  await s.fake({ outage: true });
  assert.equal((await s.hook('checkout.session.completed', { payment_intent: 'pi_away' })).status, 503);
  assert.equal((await start(await s.person())).status, 502);
  await s.fake({ outage: false });
  await s.hook('checkout.session.completed', { payment_intent: 'pi_away' });
  assert.equal(await paid(person), true);
});
test('a wrong price at Stripe sells nothing', async () => {
  for (const price of [{ unit_amount: 50 }, { currency: 'usd' }, { tax_behavior: 'exclusive' }, { active: false }, { type: 'recurring' }]) {
    await s.fake({ price });
    assert.equal((await start(await s.person())).status, 502, JSON.stringify(price));
  }
  await s.fake({ price: {} });
});
test('a deleted account leaves no open page of Stripe', async () => {
  const person = await s.person(), id = (await (await start(person)).json()).url.split('/').at(-1);
  const { sessions } = await s.fake();
  await s.fake({ sessions: { ...sessions, [id]: { ...sessions[id], status: 'complete' } } });
  // The money may just be on its way.
  assert.equal((await s.ask('/account/delete', { cookie: person.cookie, body: {} })).status, 409);
  await s.fake({ sessions });
  assert.equal((await s.ask('/account/delete', { cookie: person.cookie, body: {} })).status, 204);
  assert.equal((await s.fake()).sessions[id].status, 'expired');
  // A refund after that is no error.
  await s.payment('pi_gone', { session: id, paid: 500, refunded: 500 });
  assert.equal((await s.hook('charge.refunded', { payment_intent: 'pi_gone' })).status, 204);
});
test('without all settings nobody can pay, and the rest works', async () => {
  for (const settings of [{ STRIPE_SECRET_KEY: '' }, { STRIPE_WEBHOOK_SECRET: '' }, { STRIPE_PRICE: '' }, { STRIPE_MODE: 'live' }, { STRIPE_SECRET_KEY: 'sk_live_x' }]) {
    const bare = await server(settings);
    try {
      const person = await bare.person();
      assert.equal((await bare.about(person.cookie)).selling, false);
      assert.equal((await bare.ask('/account/pay', { cookie: person.cookie, body: {} })).status, 503);
      assert.equal((await bare.play(person)).status, 403);
      assert.equal((await bare.play(undefined, '?key=secret')).status, 101);
    } finally { await bare.mf.dispose(); }
  }
});
test('a payment in test mode opens nothing in live mode', async () => {
  const real = await server({ STRIPE_MODE: 'live', STRIPE_SECRET_KEY: 'sk_live_fake' });
  try {
    const person = await real.person();
    await real.DB.prepare('INSERT INTO payments (id, user, live, open) VALUES (?, ?, 0, 1)').bind('pi_test', person.id).run();
    assert.equal((await real.about(person.cookie)).paid, false);
    assert.equal((await real.play(person)).status, 403);
  } finally { await real.mf.dispose(); }
});
