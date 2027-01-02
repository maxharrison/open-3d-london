// The names in public rooms. Nobody types one, so nobody can write to others with it. Read all pairs in your head before you add a word.
const FIRST = ['Amber', 'Autumn', 'Brave', 'Breezy', 'Bright', 'Calm', 'Clever', 'Copper', 'Coral', 'Cosy', 'Gentle', 'Golden', 'Happy', 'Jolly', 'Kind', 'Lucky', 'Marble', 'Merry', 'Misty',
  'Quick', 'Quiet', 'Rainy', 'Silver', 'Snowy', 'Spring', 'Starry', 'Sunny', 'Swift', 'Velvet', 'Winter'];
const LAST = ['Badger', 'Falcon', 'Finch', 'Fox', 'Hare', 'Hedgehog', 'Heron', 'Kestrel', 'Kingfisher', 'Lark', 'Magpie', 'Mole', 'Moth', 'Newt', 'Otter', 'Owl', 'Pigeon', 'Puffin', 'Raven', 'Robin',
  'Seal', 'Sparrow', 'Squirrel', 'Starling', 'Swallow', 'Swan', 'Toad', 'Wren'];
const MANY = FIRST.length * LAST.length;

// The same person gets the same name in the same room, and another one elsewhere. Return what picks it, given the names of the others.
export async function namer(user, room) {
  const view = new DataView(await crypto.subtle.digest('SHA-256', new TextEncoder().encode(room + ' ' + user))), start = view.getUint32(0);
  return taken => {
    for (let i = 0; ; i++) {
      const at = (start + i) % MANY, name = FIRST[at % FIRST.length] + ' ' + LAST[Math.floor(at / FIRST.length)];
      if (!taken.includes(name)) return name;
    }
  };
}
