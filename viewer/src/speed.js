import { chipOf, detail, NAMES } from './detail.js';

// The speed test, at map.html#speed. It times a few views with each setting and shows the result as text to copy.
// It sends nothing anywhere.
const VIEWS = [['Street at Bank', [532705, 181116, 14, -28, 12, 42]], ['Over St James’s Park', [529700, 179900, 8, -500, 200, 400]],
  ['Over Battersea', [531000, 179500, 0, -1500, 450, 2500]]];

// time draws a number of frames and returns the milliseconds of each. ready waits until the view is complete.
export async function testSpeed({ gl, ui, setting, look, ready, time }) {
  const since = name => {
    const [mark] = performance.getEntriesByName(name);
    return mark ? (mark.startTime / 1000).toFixed(1) + ' s' : 'never';
  };
  const middle = list => list.sort((a, b) => a - b)[list.length >> 1].toFixed(1);
  await ready();
  const own = setting.name, lines = ['Open 3D London, speed test', '', 'Browser: ' + navigator.userAgent, 'Graphics chip: ' + chipOf(gl),
    `Memory: ${navigator.deviceMemory ? navigator.deviceMemory + ' GB or more' : 'not told by the browser'}`,
    'Processor threads: ' + navigator.hardwareConcurrency, `Window: ${innerWidth} x ${innerHeight}, ${devicePixelRatio} pixels a point`,
    'Setting: ' + setting.title, '', 'Seconds after opening the page', 'Shaders ready: ' + since('shaders'), 'A trip can start: ' + since('able'),
    'View complete: ' + since('complete'), '', 'Milliseconds for one frame'];
  for (const name of NAMES) {
    setting.use(name);
    lines.push(detail.title);
    for (const [title, view] of VIEWS) {
      ui.status(`Testing ${detail.title} · ${title}`);
      look(...view);
      const start = performance.now();
      await ready();
      const loaded = (performance.now() - start) / 1000;
      lines.push(`  ${title}: ${middle((await time(40)).slice(10))} ms, loaded in ${loaded.toFixed(1)} s`);
    }
  }
  setting.use(own);
  ui.status('');
  ui.report(lines.join('\n'));
}
