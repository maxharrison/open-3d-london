// One room for people who play together, for whoever has the secret link. Each page says where its own person is, and the room
// passes that on to the others. It keeps nothing when they have gone.
import { RATE, SIZE, readState } from '../src/state.js';

// The most people, and the most messages of one page at once.
const MOST = 32, BURST = 40;
const answer = status => new Response(null, { status });

export function play(request, env) {
  const { origin, searchParams } = new URL(request.url);
  if (request.headers.get('Upgrade') !== 'websocket') return answer(426);
  if (request.headers.get('Origin') !== origin) return answer(403);
  // Without the secret, nobody can play.
  if (!env.PLAY_KEY || searchParams.get('key') !== env.PLAY_KEY) return answer(403);
  return env.ROOM.get(env.ROOM.idFromName('first'), { locationHint: 'weur' }).fetch(request);
}

// The map and the air above it, in metres of the National Grid.
function sane(data) {
  const { way, x, y, z, time } = readState(new DataView(data));
  return way && x > 4e5 && x < 7e5 && z > 0 && z < 4e5 && Math.abs(y) < 5000 && Number.isFinite(time);
}

export class Room {
  people = new Map();
  next = 1;

  fetch() {
    const [page, socket] = Object.values(new WebSocketPair());
    socket.binaryType = 'arraybuffer';
    socket.accept();
    // Whoever says no name does not stay.
    setTimeout(() => person || socket.close(1008), 5000);
    let person, budget = BURST, since = Date.now();
    const leave = () => {
      if (!person || !this.people.delete(person.id)) return;
      this.tell({ gone: person.id });
      if (this.people.size) return;
      clearInterval(this.timer);
      this.timer = undefined;
    };
    socket.addEventListener('close', leave);
    socket.addEventListener('error', leave);
    socket.addEventListener('message', ({ data }) => {
      // Twice the usual rate, with some room for a burst.
      const now = Date.now();
      budget = Math.min(BURST, budget + (now - since) * 2 * RATE / 1000);
      since = now;
      if (budget-- < 1) {
        leave();
        return socket.close(1008);
      }
      if (typeof data !== 'string') {
        if (!person || data.byteLength !== SIZE || !sane(data)) return;
        person.news.push(new Uint8Array(data));
        if (person.news.length > 3) person.news.shift();
      } else if (person) {
        // The clock of the trains, which is the same for all.
        if (data === '?') this.send(person, JSON.stringify({ now: Date.now() }));
        // What the person wears, as its place in the list of the page.
        const [, outfit] = /^outfit (\d)$/.exec(data) ?? [];
        if (outfit) {
          person.outfit = Number(outfit);
          this.tell({ dress: person.id, outfit: person.outfit });
        }
      } else if (data.length < 200) {
        if (this.people.size >= MOST) {
          socket.send(JSON.stringify({ full: MOST }));
          return socket.close(1000);
        }
        const id = this.next++ % 65536, name = data.replace(/[^\p{L}\p{N} '-]/gu, '').trim().slice(0, 16) || 'Player ' + id;
        person = { id, name, socket, news: [] };
        socket.send(JSON.stringify({ meet: [...this.people.values()].map(({ id, name, outfit }) => ({ id, name, outfit })) }));
        this.tell({ meet: [{ id, name }] });
        this.people.set(id, person);
        this.timer ??= setInterval(() => this.pass(), 1000 / RATE);
      }
    });
    return new Response(null, { status: 101, webSocket: page });
  }

  send({ socket }, data) {
    // A connection that just broke throws. Its close event follows.
    try { socket.send(data); } catch {}
  }
  tell(message) {
    for (const person of this.people.values()) this.send(person, JSON.stringify(message));
  }
  // Send everybody one message with all that the others said since the last one.
  pass() {
    const said = [...this.people.values()].filter(({ news }) => news.length);
    if (!said.length) return;
    for (const person of this.people.values()) {
      const others = said.filter(other => other !== person), count = others.reduce((sum, { news }) => sum + news.length, 0);
      if (!count) continue;
      const data = new Uint8Array(count * (2 + SIZE));
      let at = 0;
      for (const { id, news } of others) for (const state of news) {
        data.set([id >> 8, id & 255], at);
        data.set(state, at + 2);
        at += 2 + SIZE;
      }
      this.send(person, data);
    }
    for (const person of said) person.news = [];
  }
}
