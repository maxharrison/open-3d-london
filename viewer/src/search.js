// Find streets and places by name. Generator writes the names to tiles/search.js, which loads when somebody opens the search.
// generator/PIECES.md describes the file.
const KINDS = ['', '', 'Square', 'Park', 'Station', '', 'Pub', 'Area'], MOST = 8;
// Short forms that people type. Others, such as Terr for Terrace, are the start of the word anyway.
const SHORT = { st: 'street', rd: 'road', av: 'avenue', ave: 'avenue', ln: 'lane', sq: 'square', gdns: 'gardens', gdn: 'garden', pl: 'place', ct: 'court', cl: 'close', cres: 'crescent', dr: 'drive', gt: 'great', mt: 'mount',
  pk: 'park', stn: 'station', bldgs: 'buildings', mkt: 'market', nth: 'north', sth: 'south', saint: 'st' };
const POSTCODE = /^[a-z]{1,2}\d[a-z\d]? ?(\d[a-z]{0,2})?$/;
// Small letters without accents, apostrophes and other signs.
const plain = text => text.normalize('NFD').replace(/[̀-ͯ'’‘`.]/g, '').toLowerCase().replace(/&/g, ' and ').replace(/[^a-z0-9]+/g, ' ').trim();

// How many letters differ between a word and another one, or its start, which counts half a letter more. A letter can be wrong,
// missing, too many or swapped with the next. Stop once there are more than most.
function apart(word, other, most) {
  let before, last = Array.from({ length: other.length + 1 }, (_, i) => i);
  for (let i = 1; i <= word.length; i++) {
    const now = [i];
    for (let k = 1; k <= other.length; k++) {
      now[k] = Math.min(last[k] + 1, now[k - 1] + 1, last[k - 1] + (word[i - 1] !== other[k - 1]));
      if (i > 1 && k > 1 && word[i - 1] === other[k - 2] && word[i - 2] === other[k - 1]) now[k] = Math.min(now[k], before[k - 2] + 1);
    }
    if (Math.min(...now) > most) return Infinity;
    [before, last] = [last, now];
  }
  return Math.min(last.at(-1), Math.min(...last) + .5);
}

export function searcher([districts, names, kinds, inside, x, z, sizes, turns, decks]) {
  const near = districts.map(name => ' ' + plain(name)), own = names.map(name => ' ' + plain(name));
  // How well an entry fits, or nothing: 0 the whole name, 1/2 each of its words, as in park rd for Park Road, 1 its start, 2 words
  // of it, 3 with words of the district or the kind, and 4 with a part inside a word.
  function fit(i, query, words) {
    const name = own[i];
    const kind = KINDS[kinds[i]] && ' ' + KINDS[kinds[i]].toLowerCase();
    if (name === query || kind && name + kind === query) return 0;
    if (name.startsWith(query)) return 1;
    let worst = 2;
    for (const [word, long] of words) {
      if (name.includes(word) || long && name.includes(long)) continue;
      if (near[inside[i]].includes(word) || kind && kind.startsWith(long ?? word)) worst = Math.max(worst, 3);
      else if (word.length > 3 && name.includes(word.slice(1))) worst = 4;
      else return;
    }
    return worst;
  }
  // The larger one first. A park can also be in the list as a sight.
  function best(found) {
    const seen = new Set();
    return found.sort((a, b) => a[0] - b[0] || sizes[b[1]] - sizes[a[1]]).filter(([, i]) => {
      const key = own[i] + inside[i] + KINDS[kinds[i]];
      return !seen.has(key) && seen.add(key);
    }).slice(0, MOST);
  }
  function find(text) {
    const query = ' ' + text, words = text.split(' ').map(word => [' ' + word, SHORT[word] && ' ' + SHORT[word]]), found = [];
    for (let i = 0; i < own.length; i++) {
      let rank = fit(i, query, words);
      if (rank > 0 && rank < 3) {
        const parts = own[i].split(' ').slice(1);
        if (parts.length === words.length && words.every(([word, long], k) => ' ' + parts[k] === word || ' ' + parts[k] === long)) rank = .5;
      }
      if (rank !== undefined) found.push([rank, i]);
    }
    return best(found);
  }
  // Every word of all names once, for spelling mistakes. Nobody misses the first letter often, so it has to be right.
  let all;
  function guess(text) {
    all ??= [...new Set(own.join('').split(' '))];
    const words = text.split(' ').map(word => {
      const most = word.length > 5 ? 2 : word.length > 3 ? 1 : 0, close = new Map();
      for (const other of all) if (other[0] === word[0] && other.length >= word.length - most) {
        const far = other.startsWith(word) || SHORT[word] === other ? 0 : most ? apart(word, other, most) : Infinity;
        if (far < most + 1) close.set(other, far);
      }
      return close;
    }), found = [];
    if (words.every(close => close.size)) for (let i = 0; i < own.length; i++) {
      const parts = own[i].split(' ');
      let sum = 0;
      for (const close of words) {
        let far = Infinity;
        for (const part of parts) far = Math.min(far, close.get(part) ?? Infinity);
        sum += far;
      }
      // Of two that are as close, the one with fewer other words.
      if (sum < Infinity) found.push([sum + (parts.length - 1 - words.length) / 100, i]);
    }
    return best(found);
  }
  // The best entries for what somebody has typed, and what to tell them.
  return typed => {
    const text = plain(typed);
    if (!text) return { found: [], note: '' };
    let found = find(text), note = '';
    if (POSTCODE.test(text) && found[0]?.[0] !== 0) note = 'The map does not know postcodes. Type the name of a street or place.';
    // The map has no house numbers either, so show the street.
    else if (!found.length && /^\d+[a-z]? ./.test(text)) found = find(text.replace(/^\d+[a-z]? /, ''));
    if (!found.length && !note) {
      found = guess(text.replace(/^\d+[a-z]? /, ''));
      note = found.length ? 'Did you mean one of these?' : 'Nothing found. Try only a part of the name.';
    }
    return { note, found: found.map(([, i]) => ({ title: names[i], where: [KINDS[kinds[i]], districts[inside[i]]].filter(Boolean).join(', '), x: x[i], z: z[i], size: sizes[i], way: kinds[i] < 2, heading: Math.PI * (1 - turns[i] / 180), deck: Boolean(decks[i]) })) };
  };
}
