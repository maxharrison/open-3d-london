// For the tests only, and never deployed: the real server with a fake Stripe and a fake email service.
import Stripe from 'stripe';
import worker from '../updates.js';

export { Room } from '../updates.js';

// What both know. The tests read and change it at /fake.
const now = { sessions: {}, payments: {}, mails: [] };

function stripe({ STRIPE_SECRET_KEY }) {
  const real = new Stripe(STRIPE_SECRET_KEY || 'sk_test_fake');
  const state = () => {
    if (now.outage) throw new Error('Stripe is away');
    return now;
  };
  Object.assign(real.prices, { retrieve: async () => ({ active: true, currency: 'gbp', unit_amount: 500, type: 'one_time', tax_behavior: 'inclusive', product: { tax_code: 'txcd_10103000' }, ...state().price }) });
  Object.assign(real.checkout.sessions, {
    create: async params => {
      const id = 'cs_test_' + crypto.randomUUID().replaceAll('-', '');
      state().sessions[id] = { ...params, status: 'open' };
      return { id, url: 'https://checkout.stripe.com/c/pay/' + id, expires_at: Math.floor(Date.now() / 1000) + 86400 };
    },
    expire: async id => {
      if (state().sessions[id].status !== 'open') throw new Error('This session is complete');
      now.sessions[id].status = 'expired';
    },
    list: async ({ payment_intent }) => {
      const payment = state().payments[payment_intent], session = now.sessions[payment.session];
      return { data: [{ id: payment.session, livemode: false, client_reference_id: session.client_reference_id, metadata: session.metadata, amount_total: 500, currency: 'gbp', line_items: { data: [{ quantity: 1 }] }, ...payment.as }] };
    }
  });
  Object.assign(real.paymentIntents, { retrieve: async id => {
    const payment = { ...state().payments[id] };
    if (payment.slow) await new Promise(done => setTimeout(done, payment.slow));
    return { status: payment.paid ? 'succeeded' : 'processing', amount_received: payment.paid ?? 0, currency: 'gbp', latest_charge: { paid: true, captured: true, amount_refunded: payment.refunded ?? 0 } };
  } });
  Object.assign(real.disputes, { list: async ({ payment_intent }) => ({ data: [state().payments[payment_intent].dispute].filter(Boolean).map(status => ({ status })) }) });
  Object.assign(real.charges, { retrieve: async id => ({ payment_intent: id.replace('ch_', 'pi_') }) });
  return real;
}

export default {
  async fetch(request, env) {
    const { pathname } = new URL(request.url);
    if (pathname === '/fake') {
      if (request.method === 'POST') Object.assign(now, await request.json());
      return Response.json(now);
    }
    if (pathname === '/fake/payment') {
      for (const [id, change] of Object.entries(await request.json())) now.payments[id] = { ...now.payments[id], ...change };
      return new Response();
    }
    if (pathname === '/fake/night') {
      await worker.scheduled({}, env);
      return new Response();
    }
    // In serve.js, somebody has paid on the page of Stripe.
    if (pathname === '/fake/pay') {
      const { id } = await env.DB.prepare('SELECT id FROM user WHERE email = ?').bind(await request.text()).first();
      await env.DB.prepare('INSERT INTO payments (id, user, live, open) VALUES (?, ?, 0, 1)').bind('pi_' + id, id).run();
      return new Response();
    }
    if (env.FILES && !/^\/(updates|visits|play|account)(\/|$)/.test(pathname)) return env.FILES.fetch(request);
    return worker.fetch(request, {
      ...env,
      LIMIT: { limit: async () => ({ success: !request.headers.has('X-Too-Fast') }) },
      EMAIL: { send: async mail => {
        if (now.mailOutage) throw Object.assign(new Error('E'), { code: 'E_DAILY_LIMIT_EXCEEDED' });
        now.mails.push(mail);
        return { messageId: '1' };
      } },
      STRIPE: stripe(env)
    });
  }
};
