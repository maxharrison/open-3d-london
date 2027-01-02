export const answer = status => new Response(null, { status });
// A small page of its own, for links in emails.
export const page = (title, rest) => new Response(`<!doctype html>
<html lang="en-GB">
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="robots" content="noindex">
<title>${title} · Open 3D London</title>
<style>
  body { margin: 20vh auto; max-width: 420px; padding: 0 24px; background: #12212b; color: #fff; font: 17px/1.5 system-ui; }
  h1 { font-size: 27px; }
  a { color: inherit; }
  button { padding: 10px 20px; border: 0; border-radius: 9px; background: #f4f3ea; color: #101a20; font: 600 17px system-ui; cursor: pointer; }
</style>
<h1>${title}</h1>
${rest}
<p><a href="/">Open 3D London</a></p>`, { headers: {
  'Content-Type': 'text/html; charset=utf-8',
  'Cache-Control': 'no-store',
  'Content-Security-Policy': "default-src 'none'; style-src 'unsafe-inline'; form-action 'self'; base-uri 'none'; frame-ancestors 'none'",
  // The address of this page holds the token.
  'Referrer-Policy': 'same-origin',
  'X-Content-Type-Options': 'nosniff'
} });
