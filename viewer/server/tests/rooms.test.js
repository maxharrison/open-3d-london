import assert from 'node:assert/strict';
import { after, before, test } from 'node:test';
import { SIZE, writeState } from '../../src/state.js';
import { server, until } from './server.js';

let s;
before(async () => { s = await server(); });
after(() => s.mf.dispose());
const state = () => {
  const buffer = new ArrayBuffer(SIZE);
  writeState(new DataView(buffer), { way: 'walk', kind: 0, air: false, turn: 0, x: 530000, y: 5, z: 180000, q: { x: 0, y: 0, z: 0, w: 1 }, time: 1 });
  return buffer;
};
const players = many => Promise.all(Array.from({ length: many }, () => s.player()));
const leave = async (...seats) => {
  for (const { socket, closed } of seats) if (!closed && socket.readyState === 1) socket.close();
  assert.ok(await until(async () => !await s.DB.prepare('SELECT 1 FROM seats').first()), 'a seat is left');
};
const other = (seat, name) => seat.heard.flatMap(({ meet = [] }) => meet).find(person => person.name === name);

test('there is no way in without a sign-in, a payment and the right page', async () => {
  const [player] = await players(1), visitor = await s.person();
  assert.equal((await s.play(undefined)).status, 401);
  assert.equal((await s.play({ cookie: '__Secure-london.session_token=made.up' })).status, 401);
  assert.equal((await s.play(visitor)).status, 403);
  assert.equal((await s.play(visitor, '?room=abcd2345')).status, 403);
  // What lobby.js tells the room cannot come from outside.
  for (const query of [`?user=${player.id}&ticket=x&room=abcd2345`, '?key=wrong', '?key=']) assert.equal((await s.play(visitor, query)).status, 403, query);
  for (const path of ['/guest', '/end', '/play/', '//guest']) assert.equal((await s.ask(path, { cookie: visitor.cookie, headers: { Upgrade: 'websocket' } })).status, 404, path);
  assert.equal((await s.play(player, '', { Origin: 'https://evil.example' })).status, 403);
  assert.equal((await s.ask('/play', { cookie: player.cookie })).status, 426);
  await leave(await s.play(player));
});
test('two strangers meet, with made-up names only', async () => {
  const [a, b] = await players(2), one = await s.play(a), two = await s.play(b);
  assert.equal(one.room, two.room);
  assert.match(one.you, /^[A-Z][a-z]+ [A-Z][a-z]+$/);
  assert.ok(other(two, one.you) && await until(() => other(one, two.you)));
  // No message carries words of a person, an address or an account.
  two.socket.send('Call me on 020 7946 0000');
  two.socket.send('outfit 2');
  two.socket.send(state());
  assert.ok(await until(() => one.states && one.heard.some(({ outfit }) => outfit === 2)));
  const all = JSON.stringify([one.heard, two.heard]);
  for (const secret of [a.id, b.id, a.email, b.email, '7946']) assert.ok(!all.includes(secret), secret);
  // The name stays the same in this room.
  two.socket.close();
  await until(() => one.heard.some(({ gone }) => gone));
  const back = await s.play(b, '?room=' + two.room);
  assert.equal(back.you, two.you);
  await leave(one, back);
});
test('an account is in a room once', async () => {
  const [a, b] = await players(2), watcher = await s.play(b), first = await s.play(a);
  const second = await s.play(a);
  assert.ok(await until(() => first.closed === 4000), 'a second tab in the same room');
  const third = await s.play(a, '?room=zzzz2345');
  assert.equal(third.room, 'zzzz2345');
  assert.ok(await until(() => second.closed === 4000), 'a tab in another room');
  third.socket.close();
  const many = await Promise.all(['aaaa', 'bbbb', 'cccc', 'dddd', 'eeee'].map(name => s.play(a, `?room=${name}2345`)));
  await until(() => many.filter(({ closed }) => closed).length === 4);
  await new Promise(done => setTimeout(done, 300));
  assert.equal(many.filter(({ closed }) => !closed).length, 1, 'five tabs at once');
  await leave(watcher, ...many);
});
test('a full room sends the next one to another room, and says so', async () => {
  const all = await players(34), seats = [];
  for (const person of all.slice(0, 32)) seats.push(await s.play(person, '?room=full2345'));
  assert.equal(new Set(seats.map(({ you }) => you)).size, 32);
  const friend = await s.play(all[32], '?room=full2345');
  assert.notEqual(friend.room, 'full2345');
  assert.equal(friend.moved, true);
  const stranger = await s.play(all[33]);
  assert.deepEqual([stranger.room, stranger.moved], [friend.room, false]);
  // Who reloads in a full room gets back in.
  const again = await s.play(all[0], '?room=full2345');
  assert.deepEqual([again.room, again.moved], ['full2345', false]);
  // Even if the database counts wrong, the room itself takes 32 only.
  await s.DB.prepare(`UPDATE seats SET seen = 0 WHERE room = 'full2345'`).run();
  const late = await s.play(all[33], '?room=full2345');
  assert.equal(late.moved, true);
  await leave(...seats, again, friend, stranger, late);
});
test('a friend gets into the same room through a link', async () => {
  const [a, b, c] = await players(3), one = await s.play(a, '?room=mine2345'), crowd = await s.play(b, '?room=busy2345');
  const friend = await s.play(c, '?room=' + one.room);
  assert.deepEqual([friend.room, friend.moved], [one.room, false]);
  assert.ok(other(friend, one.you));
  // A link that is not one leads to some room.
  friend.socket.close();
  const any = await s.play(c, '?room=../first');
  assert.match(any.room, /^[a-z0-9]{8}$/);
  await leave(one, crowd, any);
});
test('hidden people do not see each other, in any room, until they undo it', async () => {
  const [a, b, c] = await players(3), [one, two, three] = [await s.play(a, '?room=hide2345'), await s.play(b, '?room=hide2345'), await s.play(c, '?room=hide2345')];
  await until(() => other(one, two.you));
  const { id } = other(one, two.you);
  one.socket.send('hide ' + id);
  assert.ok(await until(() => one.heard.some(({ gone }) => gone === id) && one.heard.some(({ parted }) => parted === 'hide') && two.heard.some(({ gone }) => gone === other(two, one.you).id)));
  const before = one.states;
  two.socket.send(state());
  await until(() => three.states);
  two.socket.send('outfit 3');
  await until(() => three.heard.some(({ outfit }) => outfit === 3));
  assert.equal(one.states, before);
  assert.ok(!one.heard.some(({ outfit }) => outfit === 3));
  await leave(one, two, three);
  const [next, last] = [await s.play(a, '?room=else2345'), await s.play(b, '?room=else2345')];
  await new Promise(done => setTimeout(done, 200));
  assert.ok(!other(last, next.you) && !other(next, last.you));
  assert.equal(await s.DB.prepare('SELECT COUNT(*) AS n FROM reports').first('n'), 0);
  assert.equal((await s.ask('/account/unhide', { cookie: a.cookie, body: {} })).status, 204);
  await leave(next, last);
  const [n, l] = [await s.play(a, '?room=else2345'), await s.play(b, '?room=else2345')];
  assert.ok(other(l, n.you));
  await leave(n, l);
});
test('a report keeps little, and hides the person', async () => {
  const [a, b] = await players(2), one = await s.play(a), two = await s.play(b);
  await until(() => other(one, two.you));
  const { id } = other(one, two.you);
  for (const line of ['report 999 other', `report ${id} ${'x'.repeat(50)}`, `report ${id} toString`.slice(0, 60)]) one.socket.send(line);
  await new Promise(done => setTimeout(done, 200));
  assert.equal(await s.DB.prepare('SELECT COUNT(*) AS n FROM reports').first('n'), 0);
  await leave(one, two);
  await s.DB.prepare('DELETE FROM hides').run();
  const [x, y] = [await s.play(a), await s.play(b)];
  await until(() => other(x, y.you));
  x.socket.send(`report ${other(x, y.you).id} follow`);
  assert.ok(await until(() => x.heard.some(({ parted }) => parted === 'report')));
  const { results } = await s.DB.prepare('SELECT * FROM reports').all();
  assert.deepEqual(results.map(({ id, ...row }) => row), [{ day: new Date().toISOString().slice(0, 10), about: b.id, by: a.id, reason: 'follow' }]);
  // The other one learns only that somebody has gone.
  assert.ok(!JSON.stringify(y.heard).includes('follow'));
  await leave(x, y);
});
test('a block and a refund end a visit within half a minute', async () => {
  const [a, b, c] = await players(3), [one, two, three] = [await s.play(a), await s.play(b), await s.play(c)];
  await s.DB.prepare('INSERT INTO blocks VALUES (?, ?)').bind(a.id, '2026-01-01').run();
  await s.payment('pi_' + b.id, { refunded: 500 });
  await s.hook('charge.refunded', { payment_intent: 'pi_' + b.id });
  assert.ok(await until(() => one.closed === 4000 && two.closed === 4000, 35));
  assert.equal(three.closed, undefined);
  assert.equal((await s.play(a)).status, 403);
  assert.equal((await s.play(b)).status, 403);
  assert.ok((await s.about(a.cookie)).blocked);
  await leave(three);
});
test('the room with the secret link works as before, and apart from the others', async () => {
  const [a] = await players(1), guest = await s.play(a), old = await s.play(undefined, '?key=secret'), friend = await s.play(undefined, '?key=secret');
  old.socket.send('Ann <b>');
  assert.ok(await until(() => old.heard.length));
  assert.deepEqual(old.heard[0], { meet: [] });
  friend.socket.send('Bob');
  assert.ok(await until(() => old.heard[1]));
  assert.deepEqual(friend.heard[0].meet.map(({ name }) => name), ['Ann b']);
  old.socket.send('hide ' + old.heard[1].meet[0].id);
  friend.socket.send('?');
  await until(() => friend.heard.at(-1).now);
  friend.socket.send(state());
  assert.ok(await until(() => old.states));
  assert.equal(guest.heard.length, 1);
  await leave(guest, old, friend);
});
