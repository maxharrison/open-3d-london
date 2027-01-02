import assert from 'node:assert/strict';
import { after, before, test } from 'node:test';
import { server } from './server.js';

let s;
before(async () => { s = await server(); });
after(() => s.mf.dispose());

test('a link signs in once, with a cookie that scripts cannot read', async () => {
  const url = await s.mail('ann@example.com', { room: 'abcd2345', at: 'walk,530000,180000,5.5,90,-10' });
  const page = await s.ask(url.pathname + url.search);
  assert.equal(page.status, 200);
  // A mail program that opens the link does not use it up, and gets no cookie.
  assert.equal(page.headers.get('Set-Cookie'), null);
  const response = await s.enter(url);
  assert.equal(response.status, 303);
  assert.equal(response.headers.get('Location'), '/?together=in&room=abcd2345#walk,530000,180000,5.5,90,-10');
  const [cookie] = response.headers.getSetCookie();
  for (const part of ['HttpOnly', 'Secure', 'SameSite=Lax', 'Max-Age=2592000']) assert.ok(cookie.includes(part), part);
  assert.deepEqual(await s.about(s.cookieOf(response)), { test: true, selling: true, email: 'ann@example.com', paid: false, blocked: false, hides: false });
  const again = await s.enter(url);
  assert.match(await again.text(), /does not work any more/);
  assert.equal(again.headers.get('Set-Cookie'), null);
});
test('a link ends after five minutes', async () => {
  const url = await s.mail('late@example.com');
  const { expiresAt } = await s.DB.prepare(`SELECT expiresAt FROM verification WHERE json_extract(value, '$.email') = 'late@example.com'`).first();
  assert.ok(Math.abs(new Date(expiresAt) - Date.now() - 3e5) < 1e4);
  await s.DB.prepare('UPDATE verification SET expiresAt = ?').bind(new Date(Date.now() - 1000).toISOString()).run();
  const response = await s.enter(url);
  assert.match(await response.text(), /does not work any more/);
  assert.equal(response.headers.get('Set-Cookie'), null);
});
test('the database keeps neither the link, nor an IP address, nor the browser', async () => {
  const url = await s.mail('bob@example.com');
  assert.ok(!JSON.stringify((await s.DB.prepare('SELECT * FROM verification').all()).results).includes(url.searchParams.get('token')));
  await s.enter(url);
  for (const { ipAddress, userAgent } of (await s.DB.prepare('SELECT * FROM session').all()).results) assert.ok(!ipAddress && !userAgent);
  assert.ok(!JSON.stringify((await s.DB.prepare('SELECT * FROM emails').all()).results).match(/@|198\.51/));
});
test('the page in the email takes no code from the address', async () => {
  const text = await (await s.ask('/account/enter?token=%22%3E%3Cscript%3Ealert(1)%3C/script%3E')).text();
  assert.ok(!text.includes('<script'));
  const { headers } = await s.enter(new URL('https://x/?token=x&at=//evil.example'));
  assert.equal(headers.get('Location'), null);
  assert.equal((await s.enter(await s.mail('eve@example.com', { room: '//evil', at: 'x' }))).headers.get('Location'), '/?together=in');
});
test('nobody gets many emails', async () => {
  const send = (email, ip) => s.ask('/account/link', { body: { email }, headers: { 'CF-Connecting-IP': ip } }).then(({ status }) => status);
  assert.equal(await send('cat@example.com', '203.0.113.1'), 204);
  // Not two within a minute, and five a day.
  assert.equal(await send('CAT@example.com ', '203.0.113.2'), 429);
  for (const want of [204, 204, 204, 204, 429]) {
    await s.DB.prepare(`UPDATE emails SET last = 0 WHERE person <> 'all'`).run();
    assert.equal(await send('cat@example.com', '203.0.113.3'), want);
  }
  // Fifteen a day from one network, whichever address in it.
  for (let i = 0; i < 15; i++) assert.equal(await send(`c${i}@example.com`, `2001:db8:1:2::${i + 1}`), 204);
  assert.equal(await send('c15@example.com', '2001:db8:1:2:3:4:5:6'), 429);
  assert.equal(await send('c16@example.com', '2001:db8:1:3::1'), 204);
  assert.equal((await s.ask('/account/link', { body: { email: 'dan@example.com' }, headers: { 'X-Too-Fast': '1' } })).status, 429);
  for (const email of ['', 'x', 'a b@example.com', `${'a'.repeat(250)}@example.com`]) assert.equal(await send(email, '203.0.113.9'), 400, email);
});
test('all emails together have a limit', async () => {
  const few = await server({ EMAILS_A_DAY: '1' });
  try {
    await few.mail('one@example.com');
    await assert.rejects(few.mail('two@example.com'), /429/);
    assert.equal((await few.fake()).mails.length, 1);
  } finally { await few.mf.dispose(); }
});
test('an email that does not go out says so', async () => {
  await s.fake({ mailOutage: true });
  await assert.rejects(s.mail('eli@example.com'), /503/);
  await s.fake({ mailOutage: false });
});
test('other sites cannot do anything', async () => {
  const { cookie } = await s.person();
  for (const path of ['/account/link', '/account/enter', '/account/pay', '/account/leave', '/account/delete', '/account/unhide'])
    assert.equal((await s.ask(path, { body: {}, cookie, headers: { Origin: 'https://evil.example' } })).status, 403, path);
  // The routes of Better Auth are closed.
  for (const path of ['/account/get-session', '/account/magic-link/verify?token=x', '/account/update-user']) assert.equal((await s.ask(path, { cookie })).status, 404, path);
  assert.equal((await s.ask('/account/update-user', { cookie, body: { name: 'x' } })).status, 404);
});
test('signing out ends the sign-in on the server too', async () => {
  const { cookie } = await s.person(), response = await s.ask('/account/leave', { cookie, body: {} });
  assert.match(response.headers.get('Set-Cookie'), /Max-Age=0/);
  assert.equal((await s.about(cookie)).email, undefined);
});
test('deleting an account deletes all of it', async () => {
  const person = await s.player(), other = await s.player();
  await s.DB.prepare('INSERT INTO hides VALUES (?, ?), (?, ?)').bind(person.id, other.id, other.id, person.id).run();
  await s.DB.prepare(`INSERT INTO reports (day, about, by, reason) VALUES ('2999-01-01', ?, ?, 'other'), ('2999-01-01', ?, ?, 'other')`).bind(person.id, other.id, other.id, person.id).run();
  assert.equal((await s.ask('/account/delete', { cookie: person.cookie, body: {} })).status, 204);
  const { results } = await s.DB.prepare(`SELECT name FROM sqlite_master WHERE type = 'table' AND name NOT LIKE '\\_%' ESCAPE '\\' AND name NOT LIKE 'sqlite%'`).all();
  for (const { name } of results) {
    const rows = JSON.stringify((await s.DB.prepare(`SELECT * FROM "${name}"`).all()).results);
    assert.ok(!rows.includes(person.id) && !rows.includes(person.email), name);
  }
  assert.equal((await s.about(person.cookie)).email, undefined);
  // The report that they wrote stays, without them.
  assert.equal(await s.DB.prepare('SELECT COUNT(*) AS n FROM reports WHERE about = ? AND by IS NULL').bind(other.id).first('n'), 1);
});
test('a blocked person stays blocked with a new account for the same address', async () => {
  const person = await s.player();
  await s.DB.prepare('INSERT INTO blocks VALUES (?, ?)').bind(person.id, '2026-01-01').run();
  for (let round = 0; round < 2; round++) {
    assert.equal((await s.ask('/account/delete', { cookie: (await again()).cookie, body: {} })).status, 204);
    assert.ok((await s.about((await again()).cookie)).blocked);
  }
  async function again() {
    await s.DB.prepare('DELETE FROM emails').run();
    return s.person(person.email);
  }
});
test('the night deletes what is old', async () => {
  const person = await s.person(), day = ago => new Date(Date.now() - ago * 864e5).toISOString().slice(0, 10);
  await s.DB.prepare(`INSERT INTO reports (day, about, reason) VALUES (?, ?1, 'new'), (?, ?1, 'old')`.replace('(?, ?1', '(?2, ?1').replace('(?, ?1', '(?3, ?1')).bind(person.id, day(89), day(91)).run();
  await s.DB.prepare('INSERT INTO blocks VALUES (?, ?), (?, ?)').bind('hash-old', day(366), 'hash-new', day(300)).run();
  await s.DB.prepare('INSERT INTO emails VALUES (?, ?, 1, 0)').bind(day(1), 'x').run();
  await s.ask('/fake/night');
  const all = async sql => (await s.DB.prepare(sql).all()).results.map(row => Object.values(row)[0]);
  assert.deepEqual(await all(`SELECT reason FROM reports WHERE about = '${person.id}'`), ['new']);
  assert.deepEqual(await all(`SELECT person FROM blocks WHERE person LIKE 'hash%'`), ['hash-new']);
  assert.deepEqual(await all(`SELECT day FROM emails WHERE person = 'x'`), []);
  assert.equal((await s.about(person.cookie)).email, person.email);
});
test('while the switch is off, only the maintainer sees it', async () => {
  const off = await server({ TOGETHER: 'off', PREVIEW_KEY: 'let-me-see' });
  try {
    const quiet = await off.ask('/account');
    assert.equal(quiet.status, 204);
    assert.equal(quiet.headers.get('Set-Cookie'), null);
    assert.equal((await off.ask('/account/link', { body: { email: 'ann@example.com' } })).status, 403);
    assert.equal((await off.play(undefined)).status, 403);
    assert.equal((await off.ask('/account/preview?key=wrong')).status, 404);
    for (const cookie of ['preview=' + '0'.repeat(64), 'preview=let-me-see']) assert.equal((await off.ask('/account', { cookie })).status, 204);
    const response = await off.ask('/account/preview?key=let-me-see');
    assert.equal(response.status, 303);
    assert.equal((await off.ask('/account', { cookie: off.cookieOf(response) })).status, 200);
    // The test room with the secret link goes on.
    assert.equal((await off.play(undefined, '?key=secret')).status, 101);
  } finally { await off.mf.dispose(); }
  for (const settings of [{ AUTH_SECRET: '' }, { AUTH_SECRET: 'short' }, { TOGETHER: 'off' }]) {
    const bare = await server(settings);
    try {
      assert.equal((await bare.ask('/account')).status, 204);
      assert.equal((await bare.ask('/account/preview?key=')).status, 404);
      assert.equal((await bare.ask('/account/preview?key=undefined')).status, 404);
    } finally { await bare.mf.dispose(); }
  }
});
