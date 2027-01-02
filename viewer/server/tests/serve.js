// The whole website on this computer, with a fake Stripe and a fake email service, for viewer/tests/together.py and to try by hand:
//   npm ci --prefix viewer/server && node viewer/server/tests/serve.js [port]
// Run ./scripts/viewer.sh and viewer/site.py first. Emails show up here in the terminal. In place of the page of Stripe, POST the
// email address to /fake/pay.
import { readFile } from 'node:fs/promises';
import { extname, join, normalize } from 'node:path';
import { server } from './server.js';

const site = new URL('../../../out/site/', import.meta.url).pathname, port = Number(process.argv[2] ?? 8799);
const TYPES = { '.html': 'text/html; charset=utf-8', '.js': 'text/javascript', '.webp': 'image/webp', '.jpg': 'image/jpeg' };
// The same headers as online, so that the content policy counts here too.
const headers = [...(await readFile(site + '_headers', 'utf8')).split('\n/')[0].matchAll(/^  ([\w-]+): (.*)$/gm)].map(([, name, value]) => [name, value]);

const s = await server(Object.fromEntries(Object.entries(process.env).filter(([name]) => name === 'TOGETHER')), {
  port, host: '127.0.0.1',
  serviceBindings: { FILES: async request => {
    const path = normalize(decodeURIComponent(new URL(request.url).pathname)), file = join(site, path.endsWith('/') ? path + 'index.html' : path);
    const body = await readFile(file).catch(() => null);
    return new Response(body, { status: body ? 200 : 404, headers: [...headers, ['Content-Type', TYPES[extname(file)] ?? 'application/octet-stream']] });
  } }
});
await s.mf.ready;
console.log(`http://127.0.0.1:${port}/`);
let seen = 0;
setInterval(async () => {
  const { mails } = await s.fake();
  for (const { to, text } of mails.slice(seen)) console.log(`\nTo ${to}: ${text}`);
  seen = mails.length;
}, 500);
