// A page opened from disk may not read other files, so each file is a script. It calls the element that loads it, with what it is:
// tile, near, far, model or picture.
// From a server, take the same content out of the text, because only then the page can tell a slow file from one that never comes.
export async function read(path, kind, priority = 'auto') {
  if (location.protocol !== 'file:') {
    const text = new TextDecoder().decode(await fetchAll(new URL(path, document.baseURI).href, priority, 6));
    return JSON.parse(text.slice(text.indexOf('(') + 1, text.lastIndexOf(')')));
  }
  return new Promise((resolve, reject) => {
    const script = document.createElement('script');
    script.fetchPriority = priority;
    script.src = path;
    script.onerror = () => {
      script.remove();
      reject(new Error('Unable to load ' + script.src));
    };
    script[kind] = content => {
      script.remove();
      resolve(content);
    };
    document.head.append(script);
  });
}
// Fetch a file. A request can hang without an end, so stop it after 15 seconds without a byte, and ask again if there are tries
// left.
export async function fetchAll(url, priority = 'auto', tries = 1) {
  for (;;) {
    const stop = new AbortController();
    let timer;
    const wait = () => {
      clearTimeout(timer);
      timer = setTimeout(() => stop.abort(new Error('No answer for ' + url)), 15000);
    };
    try {
      wait();
      const answer = await fetch(url, { signal: stop.signal, priority }), parts = [];
      if (!answer.ok) throw new Error('Unable to load ' + url);
      for (const reader = answer.body.getReader(); ;) {
        const { done, value } = await reader.read();
        if (done) break;
        parts.push(value);
        wait();
      }
      return new Uint8Array(await new Blob(parts).arrayBuffer());
    } catch (error) {
      if (!--tries) throw error;
      await new Promise(resolve => setTimeout(resolve, 1500));
    } finally {
      clearTimeout(timer);
    }
  }
}
// Give up on something that does not end, so that it can be tried again. A slow line needs more than a minute for some files.
export function within(work, seconds = 120) {
  let timer;
  const late = new Promise((_, reject) => { timer = setTimeout(() => reject(new Error('This took too long')), 1000 * seconds); });
  return Promise.race([work, late]).finally(() => clearTimeout(timer));
}
export const bytesOf = encoded => Uint8Array.fromBase64 ? Uint8Array.fromBase64(encoded) : Uint8Array.from(atob(encoded), c => c.charCodeAt(0));
export const readJson = async (path, kind) =>
  new Response(new Blob([bytesOf(await read(path, kind))]).stream().pipeThrough(new DecompressionStream('gzip'))).json();
