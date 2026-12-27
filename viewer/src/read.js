// A page opened from disk may not read other files, so each file is a script. It calls the element that loads it, with what it is:
// tile, near, far, model or picture.
export function read(path, kind, priority = 'auto') {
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
export const bytesOf = encoded => Uint8Array.from(atob(encoded), c => c.charCodeAt(0));
export const readJson = async (path, kind) =>
  new Response(new Blob([bytesOf(await read(path, kind))]).stream().pipeThrough(new DecompressionStream('gzip'))).json();
