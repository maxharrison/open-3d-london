// The pages for playing together in public: sign in, pay, go into a room, hide and report people. The build makes a file of its own
// from this, which loads only for whoever opens it. It talks to server/accounts.js, and together.js draws the people.
import { LEAVE, PRICE, REASONS } from './guests.js';

const PAID = `£${(PRICE / 100).toFixed(2)}`;
const STYLE = `
  .play { max-width: 440px; }
  .play p { margin-bottom: 12px; }
  .play small, .play .small { font-size: 14px; opacity: .8; }
  .play button, .play .person { border-radius: 9px; }
  .play .main { padding: 9px 18px; background: #f4f3ea; color: #101a20; font-weight: 600; }
  .play .other { padding: 8px 14px; box-shadow: inset 0 0 0 1px #ffffff73; }
  .play button:disabled { opacity: .5; }
  .play form, .play .line { display: flex; flex-wrap: wrap; gap: 8px; margin: 0 0 12px; }
  .play input { flex: 1; min-width: 180px; padding: 8px 11px; border: 1px solid #ffffff73; border-radius: 9px; background: #0006; color: inherit; font: 16px system-ui; }
  .play .person { display: flex; flex-wrap: wrap; align-items: center; gap: 6px; margin-bottom: 6px; padding: 7px 8px 7px 12px; background: #0006; }
  .play .person b { flex: 1; min-width: 110px; font-weight: 600; }
  .play .person button { padding: 6px 11px; font-size: 14px; box-shadow: inset 0 0 0 1px #ffffff59; }
  .play .person i { width: 11px; height: 11px; border-radius: 50%; }
  .play .test { padding: 8px 12px; border-radius: 9px; background: #7a4b00; }
  .play hr { margin: 24px 0 16px; border: 0; border-top: 1px solid #ffffff2e; }
  body[data-open]:has(.play) :is(#together, #names) { display: none; }`;

// DRAFT. The maintainer has to approve this text before the switch goes on. tidy.js and accounts.js hold the times in it.
const PRIVACY = `
  <h2>Privacy when you play together</h2>
  <p>You can use the map without an account. If you sign in to play together, I store your email address, when you signed up and until
    when you are signed in. One cookie keeps you signed in for 30 days after your last visit. It serves nothing else. Without a sign-in,
    the page sets no cookie.</p>
  <p>To stop abuse, I count the sign-in emails of each day for each email address and each IP address. I store only a code made from
    the address, and delete it after a day or two. I do not store your IP address or your browser with your account.</p>
  <p>You pay on a page of Stripe, which sells on my behalf and has its own privacy policy. I never see your card. I store the number of
    the payment and whether it is valid. Stripe tells me about refunds and disputes.</p>
  <p>In a room, the others see a made-up name, where you are on the map, how you travel and what your figure wears. They never see your
    email address. There is no chat. The server passes your place on and does not store it. While you are in a room, I store in which one.</p>
  <p>If you hide somebody, I store that the two of you do not see each other, until you undo it. If you report somebody, I store who
    reported whom, the day and the reason you chose, and delete it after 90 days. The other person does not learn who it was.</p>
  <p>You can delete your account in the menu under Play together. That deletes all of this at once, and you cannot play together any more
    without paying again. Two things stay: a report that you made, without your name, for the rest of its 90 days, and, if I blocked
    your account, a code made from your email address for up to a year after the block. Stripe keeps its own record of the payment.</p>
  <p>The database is at Cloudflare, in the European Union. Cloudflare also runs this website and sends the emails. I need the account and
    the payment to give you what you bought, and the rest to keep the rooms safe. Max Harrison is responsible for this. You can ask to
    see, correct or delete your data, or object, through <a href="https://maxharrison.me" target="_blank" rel="noopener">maxharrison.me</a>,
    and complain to the <a href="https://ico.org.uk/make-a-complaint/" target="_blank" rel="noopener">Information Commissioner's Office</a>.</p>`;

const make = (tag, name = '', text = '', click) => {
  const made = document.createElement(tag);
  made.className = name;
  made.textContent = text;
  if (click) {
    made.type = 'button';
    made.onclick = click;
  }
  return made;
};
const line = (...buttons) => {
  const box = make('div', 'line');
  box.append(...buttons);
  return box;
};
const wait = seconds => new Promise(done => setTimeout(done, seconds * 1000));

export function setupPlay({ ui, together }) {
  const root = make('div', 'play'), status = make('p'), query = new URLSearchParams(location.search), style = make('style', '', STYLE);
  // state is what the server says about the account. asked is the person to report, sure is the second click to delete, and sent is the
  // address that the email went to. room and seat belong to the visit.
  let state, came = query.get('together'), wish = query.get('room'), room, seat, asked, sure = false, sent, busy = false, note = '';
  document.head.append(style);
  status.setAttribute('role', 'status');
  // The keys belong to this page while it has the focus, and not to the map.
  root.onkeydown = e => {
    e.stopPropagation();
    if (e.code === 'Escape') document.activeElement.blur();
  };
  // A reload does not go through the email or the payment again.
  if (came !== null) {
    query.delete('together');
    history.replaceState(null, '', location.pathname + (query.size ? '?' + query : '') + location.hash);
  }

  // The room and the place to come back to, from the email and from Stripe.
  const back = () => ({ room: seat?.room ?? wish ?? undefined, at: location.hash.slice(1) || undefined });
  const post = (path, body = {}) => fetch('/account/' + path, { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify(body), signal: AbortSignal.timeout(20000) })
    .catch(() => ({ status: 0 }));
  async function load() {
    const answer = await fetch('/account', { signal: AbortSignal.timeout(20000) }).catch(() => ({}));
    if (answer.status === 200) state = await answer.json();
    return answer.status === 200;
  }
  // Run what a button does, once.
  const act = run => async () => {
    if (busy) return;
    busy = true;
    note = '';
    draw();
    await run();
    busy = false;
    draw();
  };
  const button = (text, run, name = 'other') => {
    const made = make('button', name, text, act(run));
    made.disabled = busy;
    return made;
  };
  const LATER = 'That did not work. Please try again later.';

  function signIn() {
    const form = make('form'), input = make('input'), go = make('button', 'main', 'Email me a link');
    Object.assign(input, { type: 'email', required: true, maxLength: 254, autocomplete: 'email', placeholder: 'Your email', ariaLabel: 'Your email', value: sent ?? '' });
    go.disabled = busy;
    form.append(input, go);
    form.onsubmit = e => {
      e.preventDefault();
      const email = input.value;
      sent = email;
      act(async () => {
        const { status } = await post('link', { email, ...back() });
        note = status === 204 ? `Look in your email. The link works once, for five minutes.`
          : status === 400 ? 'This address does not look right. Please check it.'
          : status === 429 ? 'Too many emails for now. Wait a minute. If that does not help, try again tomorrow.' : LATER;
      })();
    };
    return [make('p', '', `It costs ${PAID} once, with VAT. Everybody who plays pays. The map itself stays free.`), form,
      make('p', 'small', 'The link signs you in, without a password. This sets a cookie.')];
  }
  const pay = () => state.selling ? [
    make('p', '', `It costs ${PAID} once, with VAT, and then it is open for good.`),
    line(button('Pay ' + PAID, async () => {
      const answer = await post('pay', back());
      if (answer.status === 200) {
        const { url } = await answer.json();
        if (new URL(url).origin === 'https://checkout.stripe.com') {
          location.href = url;
          return wait(10);
        }
      }
      if (answer.status === 409) await load();
      else note = LATER;
    }, 'main')), make('p', 'small', 'You pay on a page of Stripe. I do not see your card.')] : [make('p', '', 'Paying is not open yet.')];

  const guest = {
    get room() { return wish; },
    set room(name) { wish = name; },
    link: () => ui.link(),
    changed() {
      if (seat?.moved) {
        seat.moved = false;
        note = 'The room of this link is full, so you are in another one.';
        ui.say(note, 8000);
      }
      if (root.isConnected) draw();
    },
    parted(what) {
      note = { hide: 'You do not see each other any more.', failed: 'You do not see each other for now, but that was not saved.',
        report: 'Thank you. I look at every report. You do not see each other any more. If somebody is in danger now, call 999.' }[what];
      draw();
    },
    // After a short break the page comes back by itself. But the server may have had a reason.
    async closed(code) {
      if (seat !== guest || !await load() && code !== LEAVE) return;
      if (seat !== guest || code !== LEAVE && state.paid && !state.blocked && state.email) return;
      out();
      note = state?.blocked ? 'This account is blocked.' : !state?.email ? 'You are not signed in any more.' : !state.paid ? 'Your payment is not valid any more.' : 'You play in another tab or on another device now.';
      ui.say(note, 10000);
      if (root.isConnected) draw();
    }
  };
  function enter() {
    seat = guest;
    room = together.enter(guest);
    ui.close();
    // The others see only who is on the way.
    if (!document.body.dataset.mode && !('arriving' in document.body.dataset)) ui.openStart();
  }
  function out() {
    together.leave();
    seat = room = undefined;
  }

  function people() {
    const { others } = room;
    return [make('p', '', `You are ${seat.you ?? '…'}. ${others.length ? 'The others here:' : 'Nobody else is here yet.'}`), ...others.map(({ id, name, colour }) => {
      const box = make('div', 'person'), dot = make('i');
      dot.style.background = colour;
      box.append(dot, make('b', '', name));
      if (asked === id) {
        box.append(...Object.entries(REASONS).map(([reason, text]) => button(text, () => {
          asked = undefined;
          room?.part(id, reason);
        })), button('Cancel', () => { asked = undefined; }));
      } else box.append(button('Go to', () => room?.go(id)), button('Hide', () => room?.part(id)), button('Report', () => { asked = id; }));
      return box;
    }), line(make('button', 'main', 'Copy link for friends', async e => {
      const { target } = e;
      await navigator.clipboard.writeText(ui.link()).then(() => { target.textContent = 'Link copied ✓'; }, () => ui.report(ui.link()));
    }), button('Leave the room', out)), make('p', 'small', 'Each friend needs an account. The link leads to this room as long as it has a place.')];
  }
  const account = () => [make('hr'), make('p', 'small', 'Signed in as ' + state.email), line(
    button('Sign out', async () => {
      out();
      const { status } = await post('leave');
      if (status !== 204) note = LATER;
      sent = undefined;
      await load();
    }),
    ...state.hides && !seat ? [button('Show hidden people again', async () => {
      const { status } = await post('unhide');
      note = status === 204 ? 'You can meet them again.' : LATER;
      await load();
    })] : [],
    button(sure ? 'Yes, delete it for good' : 'Delete my account', async () => {
      if (!sure) {
        sure = true;
        note = 'This deletes your account and its data at once. ' + (state.paid ? 'You lose what you paid for, and the money does not come back by itself.' : '');
        return;
      }
      sure = false;
      const { status } = await post('delete');
      if (status === 204) {
        out();
        sent = undefined;
      }
      note = status === 204 ? 'Your account is deleted.' : status === 409 ? 'A payment may be on its way. Please try again in some minutes.' : LATER;
      await load();
    }), ...sure ? [button('Cancel', () => { sure = false; })] : [])];

  function draw() {
    // Whoever types goes on typing, and the keys stay on their button.
    const typed = root.querySelector('input')?.value, at = [...root.querySelectorAll('button, input')].indexOf(document.activeElement), privacy = make('button', 'small', 'Privacy', () => ui.text(PRIVACY));
    status.textContent = note;
    privacy.style.textDecoration = 'underline';
    root.replaceChildren(make('h2', '', 'Play together'),
      ...state?.test ? [make('p', 'test', 'This is a test. No real money moves.')] : [],
      ...seat ? people() : [
        make('p', '', 'Meet other people on the map, up to 32 in a room. They see where you are, your figure and a made-up name. There is no chat, and you can hide or report anybody.'),
        ...!state ? [make('p', '', busy ? 'Loading…' : 'There is no connection. Please try again later.')]
          : !state.email ? signIn()
          : state.blocked ? [make('p', '', 'This account is blocked. If you think that is a mistake, get in touch through maxharrison.me.')]
          : !state.paid ? pay()
          : [line(button(wish ? 'Join the room of this link' : 'Join a room', enter, 'main'))]],
      status, ...state?.email ? account() : [], privacy);
    const input = root.querySelector('input');
    if (input && typed) input.value = typed;
    if (at >= 0) root.querySelectorAll('button, input')[at]?.focus();
  }

  async function open() {
    note = '';
    asked = undefined;
    sure = false;
    ui.text(root);
    busy = !state;
    draw();
    await load();
    busy = false;
    if (came === 'paid' && state?.email) {
      // The message from Stripe to the server can take a moment longer than the way back here.
      for (let i = 0; i < 15 && !state.paid; i++) {
        note = 'Waiting for the payment…';
        draw();
        await wait(2);
        await load();
      }
      note = state.paid ? 'Thank you. Your payment has arrived.' : 'Your payment has not arrived yet. Look here again in some minutes, and do not pay twice.';
    }
    came = null;
    draw();
  }
  // Somebody can open the link of the email in another tab, and come back to this one.
  document.addEventListener('visibilitychange', async () => {
    if (document.hidden || !root.isConnected || seat || busy || came !== null) return;
    const before = state?.email;
    if (await load() && state.email !== before) note = '';
    draw();
  });
  return {
    open,
    // The page about the map says that it sets no cookies. That is not the whole truth once people can sign in.
    about: text => ui.text(text.replace('The page sets no cookies, does not track you', 'The page sets a cookie only if you sign in to play together. It does not track you') + PRIVACY)
  };
}
