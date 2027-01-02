// One room for people who play together. Each page says where its own person is, and the room passes that on to the others. It keeps
// nothing when they have gone. The first room is for whoever has the secret link. lobby.js lets guests into the public ones, where
// each person has an account, a made-up name, and a way to hide and to report others.
import { REASONS } from '../src/reasons.js';
import { RATE, SIZE, readState } from '../src/state.js';
import { namer } from './names.js';
import { answer } from './page.js';
import { allowed, live } from './switch.js';

// The most people, and the most messages of one page at once.
export const MOST = 32;
const BURST = 40;
// Every so many milliseconds a public room looks who may still be there. LEAVE tells a page not to come back by itself.
const LOOK = 30000, LEAVE = 4000;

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

// Whether two people do not see each other, because one of them hid the other.
const apart = (a, b) => Boolean(a.apart?.has(b.user));

export class Room {
  people = new Map();
  next = 1;
  constructor(state, env) {
    this.env = env;
  }

  // Only lobby.js can ask for anything but /play, because the address of a visitor always has that path.
  async fetch(request) {
    const { pathname, searchParams } = new URL(request.url), guest = pathname === '/guest' && Object.fromEntries(searchParams);
    if (pathname === '/end') {
      for (const person of this.people.values()) if (person.ticket === searchParams.get('ticket')) person.end();
      return answer(204);
    }
    if (!guest) return this.open();
    const { results } = await this.env.DB.prepare('SELECT other AS id FROM hides WHERE user = ?1 UNION SELECT user FROM hides WHERE other = ?1').bind(guest.user).all();
    const pick = await namer(guest.user, guest.room), others = [...this.people.values()].filter(({ user }) => user !== guest.user);
    if (others.length >= MOST) return answer(409);
    // A second tab of the same account takes the place of the first one.
    for (const person of this.people.values()) if (person.user === guest.user) person.end();
    const response = this.open({ ...guest, name: pick(others.map(({ name }) => name)), apart: new Set(results.map(({ id }) => id)) });
    this.look();
    return response;
  }

  open(guest) {
    const [page, socket] = Object.values(new WebSocketPair());
    socket.binaryType = 'arraybuffer';
    socket.accept();
    // Whoever says no name does not stay.
    setTimeout(() => person || socket.close(1008), 5000);
    let person, budget = BURST, since = Date.now();
    const leave = () => {
      if (!person || !this.people.delete(person.id)) return;
      this.tell({ gone: person.id }, person);
      // If this fails, the seat is empty a little later.
      if (guest) this.env.DB.prepare('DELETE FROM seats WHERE ticket = ?').bind(guest.ticket).run().catch(() => {});
      if (this.people.size) return;
      clearInterval(this.timer);
      clearInterval(this.looks);
      this.timer = this.looks = undefined;
    };
    const enter = (name, id = this.next++ % 65536) => {
      name ||= 'Player ' + id;
      person = { id, name, socket, news: [], ...guest, end() { leave(); socket.close(LEAVE); } };
      const meet = [...this.people.values()].filter(other => !apart(person, other)).map(({ id, name, outfit }) => ({ id, name, outfit }));
      socket.send(JSON.stringify(guest ? { you: name, room: guest.room, moved: Boolean(guest.full), meet } : { meet }));
      this.tell({ meet: [{ id, name }] }, person);
      this.people.set(id, person);
      this.timer ??= setInterval(() => this.pass(), 1000 / RATE);
      if (guest) this.looks ??= setInterval(() => this.look(), LOOK);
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
          this.tell({ dress: person.id, outfit: person.outfit }, person);
        }
        const [, what, id, reason] = /^(hide|report) (\d{1,5})(?: (\w{1,10}))?$/.exec(data) ?? [], other = guest && this.people.get(Number(id));
        if (other && other !== person && !apart(person, other)) this.part(person, other, what === 'report' && Object.hasOwn(REASONS, reason) && reason);
      } else if (data.length < 200) {
        if (this.people.size >= MOST) {
          socket.send(JSON.stringify({ full: MOST }));
          return socket.close(1000);
        }
        enter(data.replace(/[^\p{L}\p{N} '-]/gu, '').trim().slice(0, 16));
      }
    });
    if (guest) enter(guest.name);
    return new Response(null, { status: 101, webSocket: page });
  }

  send({ socket }, data) {
    // A connection that just broke throws. Its close event follows.
    try { socket.send(data); } catch {}
  }
  // Tell everybody something about one person, but not those who do not see that one.
  tell(message, about) {
    for (const person of this.people.values()) if (!apart(person, about)) this.send(person, JSON.stringify(message));
  }
  // Two people stop seeing each other, now and in every other room. A report with a reason is for the maintainer.
  async part(person, other, reason) {
    const { DB } = this.env;
    person.apart.add(other.user);
    other.apart.add(person.user);
    this.send(person, JSON.stringify({ gone: other.id }));
    this.send(other, JSON.stringify({ gone: person.id }));
    try {
      await DB.batch([
        DB.prepare('INSERT OR IGNORE INTO hides (user, other) VALUES (?, ?)').bind(person.user, other.user),
        ...reason ? [DB.prepare('INSERT OR IGNORE INTO reports (day, about, by, reason) VALUES (?, ?, ?, ?)').bind(new Date().toISOString().slice(0, 10), other.user, person.user, reason)] : []
      ]);
      this.send(person, JSON.stringify({ parted: reason ? 'report' : 'hide' }));
    } catch {
      this.send(person, JSON.stringify({ parted: 'failed' }));
    }
  }
  // Whoever lost the right to play, or went to another room, has to leave.
  async look() {
    const here = [...this.people.values()].filter(({ ticket }) => ticket);
    if (!here.length) return;
    try {
      const { results } = await this.env.DB.prepare(`UPDATE seats SET seen = ?1 WHERE ticket IN (SELECT value FROM json_each(?2)) AND ${allowed('seats.user', '?3')} RETURNING ticket`)
        .bind(Date.now(), JSON.stringify(here.map(({ ticket }) => ticket)), live(this.env)).all();
      const right = new Set(results.map(({ ticket }) => ticket));
      for (const person of here) if (!right.has(person.ticket)) person.end();
    } catch (error) {
      // The next look comes soon.
      console.error('The room could not look who may be here', error.message);
    }
  }
  // Send everybody one message with all that the others said since the last one.
  pass() {
    const said = [...this.people.values()].filter(({ news }) => news.length);
    if (!said.length) return;
    for (const person of this.people.values()) {
      const others = said.filter(other => other !== person && !apart(person, other)), count = others.reduce((sum, { news }) => sum + news.length, 0);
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
