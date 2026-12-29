import { SOURCES } from './sources.js';

// Count in which squares of the map people are, and for how long, to know which places matter. The server adds the numbers to
// the totals of the day. Nothing says who sent them, and they are sorted, so that they do not tell the order of the squares.
// about.js tells people about it.
// Seconds without any change until nobody seems to be there, and the most squares to send at once.
const REST = 60, MANY = 300;

// way says how somebody travels, square in which cell that is, or nothing while it does not count, and trip changes each time
// somebody is put down at a new place. still changes with the view.
export function setupVisits({ way, square, trip, still }) {
  // A page from disk has no server. Tests are not visitors.
  if (location.protocol === 'file:' || navigator.webdriver) return;
  // Whoever comes through a link such as /?from=hn counts once for that site. This goes on its own, so that nothing ties it to the
  // squares. Then the name leaves the address, because a reload or a copy of it is not another visit from there.
  const query = new URLSearchParams(location.search), from = query.get('from');
  if (from !== null) {
    query.delete('from');
    history.replaceState(null, '', location.pathname + (query.size ? '?' + query : '') + location.hash);
  }
  if (SOURCES.includes(from)) navigator.sendBeacon('/visits', JSON.stringify(from));
  let counts = new Map(), before = {}, last, lastTrip, rested = 0;
  setInterval(() => {
    const now = { way: way(), square: square(), view: still() };
    rested = now.view === before.view ? rested + 1 : 0;
    // Only what lasts for two looks in a row counts, so that a quick drag over the map does not. Nor does an empty chair.
    if (!document.hidden && now.square && now.square === before.square && now.way === before.way && rested < REST) {
      const key = now.square + ' ' + now.way, count = counts.get(key) ?? [0, 0, 0], started = !last || trip() !== lastTrip || last.way === 'look' && now.way !== 'look';
      if (started) count[0]++;
      else if (now.square !== last.square) count[1]++;
      count[2]++;
      counts.set(key, count);
      last = now;
      lastTrip = trip();
      if (counts.size >= MANY) send();
    }
    before = now;
  }, 1000);
  function send() {
    if (!counts.size) return;
    const rows = [...counts].sort(([a], [b]) => a < b ? -1 : 1).map(([key, count]) => [...key.split(' '), ...count]);
    // Forget them once they are on their way, so that nothing counts twice.
    if (navigator.sendBeacon('/visits', JSON.stringify(rows))) counts = new Map();
  }
  document.addEventListener('visibilitychange', () => { if (document.hidden) send(); });
  addEventListener('pagehide', send);
}
