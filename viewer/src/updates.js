import { CONSENT, NOW } from './consent.js';

// What is planned, in the order of ROADMAP.md. The card shows the first three. Change both files together.
const PLANNED = [
  'Boats on the Thames',
  'More Tube lines and stations',
  'Main line trains that you can ride',
  'The real time, weather and tides of London',
  'Going inside landmarks',
  'London through time, such as 1666 and the Blitz',
  'Online multiplayer'
];
const planned = `
  <h2>Planned</h2>
  <p>In no fixed order, and without dates.</p>
  <ul>${PLANNED.map(line => `<li>${line}</li>`).join('')}</ul>`;

// The part of the page about the map that says what happens to an email address.
export const privacy = `
  <h2>Privacy of the email list</h2>
  <p>If you sign up for updates, I store your email address, whether you want to hear about online multiplayer, the time, and
    which version of the text you agreed to. I use them only to send you updates about Open 3D London. I give them to nobody else.</p>
  <p>The list is in a database at Cloudflare, in the European Union. Cloudflare also runs this website. It uses your IP address for
    a moment to stop too many sign-ups. The list does not contain it.</p>
  <p>Every email will have a link that deletes your address from the list. You can also ask to see or delete it at any time.</p>
  <p>Max Harrison is responsible for the list. You can get in touch through
    <a href="https://maxharrison.me" target="_blank" rel="noopener">maxharrison.me</a>.</p>`;

// The card on the start screen with what is planned, and a form to hear about it. The page keeps this one element, so that
// a half-typed address survives when the list beside it is drawn again.
// show opens a page of text in the menu.
export function setupUpdates(show) {
  const words = CONSENT[NOW], card = document.createElement('details');
  card.className = 'updates';
  // In a low window it is one line that opens. Below the list there is always room.
  card.open = matchMedia('(min-height: 721px), (max-width: 920px)').matches;
  card.innerHTML = `
    <summary>More accurate every day</summary>
    <p>Planned: ${PLANNED.slice(0, 3).map(line => line[0].toLowerCase() + line.slice(1)).join(', ')} and more. <a class="all" href="#">See all</a></p>
    ${location.protocol === 'file:' ? '<p>You can sign up for updates <a href="https://open-3d-london.maxharrison.me" target="_blank" rel="noopener">on the website</a>.</p>' : `
    <form>
      <input type="email" name="email" required maxlength="254" autocomplete="email" placeholder="Your email" aria-label="Your email">
      <button>${words.button}</button>
      <label class="trap" aria-hidden="true">Leave this empty <input name="website" tabindex="-1" autocomplete="off"></label>
      <label><input type="checkbox" name="multiplayer"> ${words.multiplayer}</label>
      <small>${words.note} <a class="privacy" href="#">Privacy</a></small>
    </form>
    <p role="status"></p>`}`;
  // The keys belong to the form while it has the focus, and not to the map.
  card.onkeydown = e => {
    e.stopPropagation();
    if (e.code === 'Escape') document.activeElement.blur();
  };
  card.addEventListener('click', e => {
    const text = { all: planned, privacy }[e.target.className];
    if (!text) return;
    e.preventDefault();
    show(text);
  });
  const form = card.querySelector('form'), status = card.querySelector('[role]');
  if (!form) return card;
  form.onsubmit = async e => {
    e.preventDefault();
    const button = form.querySelector('button'), body = new URLSearchParams(new FormData(form));
    body.set('consent', NOW);
    button.disabled = true;
    status.textContent = '';
    const answer = await fetch('/updates', { method: 'POST', body, signal: AbortSignal.timeout(15000) }).catch(() => ({}));
    button.disabled = false;
    if (answer.ok) form.remove();
    status.textContent = answer.ok ? 'Thank you. You will hear from me when there is news.'
      : answer.status === 400 ? 'This address does not look right. Please check it.'
      : answer.status === 429 ? 'Too many tries. Please wait a minute.'
      : 'That did not work. Please try again later.';
  };
  return card;
}
