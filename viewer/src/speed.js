import { chipOf, detail, NAMES } from './detail.js';

// The speed test, at map.html#speed. It times a few views with each setting and shows the result as text to copy.
// It sends nothing anywhere.
const VIEWS = [['Street at Bank', [532705, 181116, 14, -28, 12, 42]], ['Over St James’s Park', [529700, 179900, 8, -500, 200, 400]],
  ['Over Battersea', [531000, 179500, 0, -1500, 450, 2500]]];

// Times the graphics chip alone, where the browser allows it. read gives the milliseconds of the frames since the last time.
export function chipClock(gl) {
  const { TIME_ELAPSED_EXT: kind } = gl.getExtension('EXT_disjoint_timer_query_webgl2') ?? {};
  let asked = [];
  return {
    begin() { if (kind) gl.beginQuery(kind, asked[asked.push(gl.createQuery()) - 1]); },
    end() { if (kind) gl.endQuery(kind); },
    read() {
      const times = asked.filter(query => gl.getQueryParameter(query, gl.QUERY_RESULT_AVAILABLE)).map(query => gl.getQueryParameter(query, gl.QUERY_RESULT) / 1e6);
      asked = [];
      return times;
    }
  };
}

// time draws a number of frames and returns the milliseconds of each, and those of the page alone. ready waits until the view
// is complete.
export async function testSpeed({ gl, ui, setting, look, clock, spent, pixels, ready, time }) {
  const since = name => {
    const [mark] = performance.getEntriesByName(name);
    return mark ? (mark.startTime / 1000).toFixed(1) + ' s' : 'never';
  };
  const middle = list => list.length ? list.sort((a, b) => a - b)[list.length >> 1].toFixed(1) : '?';
  await ready();
  const own = setting.name, lines = ['Open 3D London, speed test', '', 'Browser: ' + navigator.userAgent, 'Graphics chip: ' + chipOf(gl),
    `Memory: ${navigator.deviceMemory ? navigator.deviceMemory + ' GB or more' : 'not told by the browser'}`,
    'Processor threads: ' + navigator.hardwareConcurrency, `Window: ${innerWidth} x ${innerHeight}, ${devicePixelRatio} pixels a point`,
    'Setting: ' + setting.title, '', 'Seconds after opening the page', 'Shaders ready: ' + since('shaders'), 'A trip can start: ' + since('able'),
    'View complete: ' + since('complete'), '', 'Milliseconds for one frame, with those of the page and of the graphics chip alone'];
  for (const [name, part] of [[NAMES[0], .5], ...NAMES.map(name => [name, 1])]) {
    setting.use(name);
    lines.push(`${detail.title}, ${pixels(part)} pixels`);
    for (const [title, view] of VIEWS) {
      ui.status(`Testing ${detail.title} · ${title}`);
      const start = performance.now(), before = { ...spent };
      look(...view);
      await ready();
      const loaded = (performance.now() - start) / 1000, files = spent.files - before.files;
      await time(10);
      clock.read();
      const list = await time(30);
      // The chip tells its times a little later.
      await new Promise(resolve => setTimeout(resolve, 300));
      const each = key => Math.round((spent[key] - before[key]) / files);
      lines.push(`  ${title}: ${middle(list.map(([all]) => all))} ms, page ${middle(list.map(([, page]) => page))}, chip ${middle(clock.read())}`,
        `    loaded in ${loaded.toFixed(1)} s` + (files ? `: ${files} files, each ${each('fetched')} ms to come, ${each('worked')} ms to unpack and ${each('built')} ms for its shaders` : ''));
    }
  }
  pixels(1);
  setting.use(own);
  ui.status('');
  ui.report(lines.join('\n'));
}
