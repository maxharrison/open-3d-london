// Find streets and places by name. Generator writes the names to tiles/search.js, which loads when somebody opens the search.
// generator/PIECES.md describes the file.
const KINDS = ['', '', 'Square', 'Park', 'Station', '', 'Pub', 'Area'], MOST = 8;
// Short forms that people type. Others, such as St for Street, are the start of the word anyway.
const SHORT = { rd: 'road', ln: 'lane', sq: 'square', gdns: 'gardens', gdn: 'garden', pl: 'place', ct: 'court', cl: 'close', cres: 'crescent', dr: 'drive', gt: 'great', mt: 'mount',
  pk: 'park', stn: 'station', bldgs: 'buildings', mkt: 'market', nth: 'north', sth: 'south', saint: 'st' };
const POSTCODE = /^[a-z]{1,2}\d[a-z\d]? ?(\d[a-z]{0,2})?$/;
// Small letters without accents, apostrophes and other signs.
const plain = text => text.normalize('NFD').replace(/[̀-ͯ'’‘`.]/g, '').toLowerCase().replace(/&/g, ' and ').replace(/[^a-z0-9]+/g, ' ').trim();

export function searcher([districts, names, kinds, inside, x, z, sizes, turns]) {
  const near = districts.map(name => ' ' + plain(name)), own = names.map(name => ' ' + plain(name));
  // How well an entry fits, or nothing: 0 the whole name, 1 its start, 2 words of it, 3 with words of the district or the kind, and
  // 4 with a part inside a word.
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
  function find(text) {
    const query = ' ' + text, words = text.split(' ').map(word => [' ' + word, SHORT[word] && ' ' + SHORT[word]]), found = [];
    for (let i = 0; i < own.length; i++) {
      const rank = fit(i, query, words);
      if (rank !== undefined) found.push([rank, i]);
    }
    // The larger one first. A park can also be in the list as a sight.
    const seen = new Set();
    return found.sort((a, b) => a[0] - b[0] || sizes[b[1]] - sizes[a[1]]).filter(([, i]) => {
      const key = own[i] + inside[i] + KINDS[kinds[i]];
      return !seen.has(key) && seen.add(key);
    }).slice(0, MOST);
  }
  // The best entries for what somebody has typed, and what to tell them.
  return typed => {
    const text = plain(typed);
    if (!text) return { found: [], note: '' };
    let found = find(text), note = '';
    if (POSTCODE.test(text) && found[0]?.[0] !== 0) note = 'The map does not know postcodes. Type the name of a street or place.';
    // The map has no house numbers either, so show the street.
    else if (!found.length && /^\d+[a-z]? ./.test(text)) found = find(text.replace(/^\d+[a-z]? /, ''));
    if (!found.length) note ||= 'Nothing found. Try only a part of the name.';
    return { note, found: found.map(([, i]) => ({ title: names[i], where: [KINDS[kinds[i]], districts[inside[i]]].filter(Boolean).join(', '), x: x[i], z: z[i], size: sizes[i], way: kinds[i] < 2, heading: Math.PI * (1 - turns[i] / 180) })) };
  };
}
