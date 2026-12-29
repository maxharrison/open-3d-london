// check.py puts this into the page before the page's own scripts. It holds the clock of the page: every frame runs from here, so a
// walk can take its steps one after the other without waiting for the screen. The page itself stays as it was published.
(() => {
  const STEP = 1000 / 30, body = () => document.body;
  const clock = performance.now.bind(performance), sleep = ms => new Promise(resolve => setTimeout(resolve, ms));
  const faults = new Set(), frames = new Map(), painters = new Set();
  let held, count = 0, draws = 0, muted = false, walking = false, jobs = 0, gl;

  // Errors, and files that did not come.
  const fault = text => faults.add(String(text).replace(/(Error: )?Unable to load /, 'No file ').replace(/\S+\/(?=(tiles|textures|horizon|minimap)\/)/g, '').slice(0, 300));
  addEventListener('error', e => fault(e.target?.src ? 'No file ' + e.target.src : e.message), true);
  addEventListener('unhandledrejection', e => fault(e.reason));
  console.error = (...all) => fault(all.join(' '));

  // The clock. held is the time while it stands still.
  performance.now = () => held ?? clock();
  requestAnimationFrame = run => (frames.set(++count, run), count);
  cancelAnimationFrame = id => frames.delete(id);
  for (const name of ['drawElements', 'drawArrays', 'drawElementsInstanced', 'drawArraysInstanced', 'drawRangeElements']) {
    const draw = WebGL2RenderingContext.prototype[name];
    WebGL2RenderingContext.prototype[name] = function (...all) {
      gl = this;
      draws++;
      if (!muted) draw.apply(this, all);
    };
  }
  // Run the frames that wait: all of them, only those that paint, or only the others.
  function run(which) {
    for (const [id, frame] of [...frames]) {
      if (!frames.has(id) || which && painters.has(frame) !== (which === 'paint')) continue;
      frames.delete(id);
      const before = draws;
      frame(performance.now());
      if (draws > before) painters.add(frame);
    }
  }
  (function beat() {
    run(walking && 'paint');
    setTimeout(beat, 8);
  })();

  // The page is complete when it says so and no file is on its way, neither from the disk nor in a worker.
  const Hired = Worker;
  Worker = class extends Hired {
    constructor(...all) {
      super(...all);
      this.addEventListener('message', ({ data }) => { if (data.id !== undefined) jobs--; });
    }
    postMessage(message, ...rest) {
      if (message.id !== undefined) jobs++;
      super.postMessage(message, ...rest);
    }
  };
  const idle = () => body()?.dataset.ready === 'true' && !jobs && !document.head.querySelector('script[src]');
  // After an error it may never be complete, so that gets a few seconds only.
  async function settle(quiet = 160, limit = 60000) {
    const start = clock();
    for (let busy = start; clock() - busy < quiet; await sleep(10)) {
      stop();
      if (!idle()) busy = clock();
      if (clock() - start < (faults.size ? 4000 : limit)) continue;
      if (!faults.size) fault('Not complete after ' + limit / 1000 + ' s');
      return;
    }
  }
  // The page shows this when it cannot go on.
  function stop() {
    const problem = document.getElementById('problem');
    if (problem) throw problem.firstChild.textContent;
  }

  // Nobody holds the mouse here, so the page turns the view by dragging. Controllers on this computer stay out of it.
  Element.prototype.requestPointerLock = () => {};
  navigator.getGamepads = () => [];
  const key = (code, down) => dispatchEvent(new KeyboardEvent(down ? 'keydown' : 'keyup', { code, cancelable: true }));
  // Where the person is, from the link for reports: easting, northing, height and the bearing of the view.
  function where() {
    const link = document.getElementById('fault');
    link.onclick();
    return decodeURIComponent(link.href).match(/E([\d.]+) N([\d.]+) · height (-?[\d.]+) m · .*?looking to (\d+)/).slice(1).map(Number);
  }

  function label(name) {
    document.head.insertAdjacentHTML('beforeend', '<style>body::before, body::after, body > :not(canvas, #name) { display: none !important } #name { position: fixed; top: 0; left: 0; padding: 6px 12px; background: #000; color: #fff; font: 30px sans-serif }</style>');
    body().insertAdjacentHTML('beforeend', '<div id="name"></div>');
    document.getElementById('name').textContent = name;
  }

  // The start screen shows the start of the route instead of its own places.
  let start;
  const map = Array.prototype.map;
  Array.prototype.map = function (...all) {
    if (!start || !this[0]?.walk || !this[0].fly) return map.apply(this, all);
    Array.prototype.map = map;
    const [[east, north, up], [x, y] = [east, north + 1]] = start, spot = [east, north, up, Math.atan2(x - east, y - north) * 180 / Math.PI];
    return map.call([{ title: 'Start', view: [east, north, up, -30, 25, 30], walk: spot, cycle: spot, drive: spot, fly: spot }], ...all);
  };

  globalThis.check = {
    // This one and hold are for before the page loads.
    route(points) { start = points; },
    settle: () => settle().catch(fault).then(() => [...faults]),
    // Let the time of the page stand still, so that water and cranes stand where they stand in the other map.
    hold() { held = 1000; },
    // Draw the view with its name, and nothing else of the page.
    still(name) {
      label(name);
      for (let i = 0; i < 4; i++) {
        dispatchEvent(new Event('resize'));
        run();
      }
    },
    // The middle time of a frame in milliseconds, with the work of the graphics chip.
    time() {
      const [paint] = [...painters].slice(-1), pixel = new Uint8Array(4), wait = () => gl.readPixels(0, 0, 1, 1, gl.RGBA, gl.UNSIGNED_BYTE, pixel);
      const list = Array.from({ length: 24 }, () => {
        wait();
        const from = clock();
        paint(performance.now());
        wait();
        return clock() - from;
      });
      return list.sort((a, b) => a - b)[12];
    },
    walk: (name, points) => walk(points).catch(fault).then((metres = 0) => {
      muted = false;
      if (faults.size) label(name + ': ' + [...faults].join(', '));
      run('paint');
      return [metres, [...faults]];
    })
  };

  // Run along the points in straight lines, and step round what is narrow, such as a post. Say where it went wrong: stuck, a
  // fall, or at another height than the route has. Return how many metres it was.
  async function walk(points) {
    const from = clock(), wait = async done => {
      while (!done()) {
        stop();
        if (clock() - from > (faults.size ? 10000 : 60000)) throw 'The walk did not start';
        await sleep(20);
      }
    };
    await wait(() => document.querySelector('.row > button'));
    document.querySelector('.row > button').click();
    document.querySelector('.row > button').click();
    await wait(() => body().dataset.mode === 'walk');
    await settle();
    held = clock();
    walking = muted = true;
    key('KeyW', true);
    key('ShiftLeft', true);
    const spot = p => 'E' + p[0].toFixed(1) + ' N' + p[1].toFixed(1) + ' at ' + p[2].toFixed(1) + ' m', heights = [];
    let at = where(), next = 0, metres = 0, best = Infinity, waited = 0, aside = 0, tries = 0;
    if (Math.hypot(at[0] - points[0][0], at[1] - points[0][1]) > 3) throw 'Started at ' + spot(at) + ', away from the route';
    for (let step = 1; next < points.length; step++) {
      const [east, north, up] = points[next], far = Math.hypot(east - at[0], north - at[1]);
      if (far < .6) {
        if (up !== undefined && Math.abs(at[2] - up) > .8) fault('at another height, ' + spot(at) + ' and not ' + up + ' m');
        next++;
        best = Infinity;
        continue;
      }
      if (far < best - .2) [best, waited, tries] = [far, 0, 0];
      else if (aside) aside -= Math.sign(aside);
      else if (++waited > 15 && tries < 2) [aside, waited] = [tries++ ? -16 : 8, 0];
      if (waited > 45) {
        fault('stuck at ' + spot(at) + ', ' + far.toFixed(1) + ' m before point ' + (next + 1));
        break;
      }
      // Dragging by one pixel turns the view by .004.
      const turn = ((Math.atan2(east - at[0], north - at[1]) * 180 / Math.PI + 60 * Math.sign(aside) - at[3] + 540) % 360 - 180) * Math.PI / 180;
      gl.canvas.dispatchEvent(new PointerEvent('pointermove', { movementX: -turn / .004, buttons: 1 }));
      held += STEP;
      run('other');
      const last = at;
      at = where();
      metres += Math.hypot(at[0] - last[0], at[1] - last[1]);
      // Stairs go down slower than this.
      heights.unshift(at[2]);
      if (heights[7] - at[2] > .9 && heights[19] - at[2] > 1.5) {
        fault('fell at ' + spot(at));
        break;
      }
      // Let the page load what comes near.
      if (step % 30 === 0) {
        await sleep(0);
        run('paint');
        if (!idle()) await settle(20);
      }
    }
    key('KeyW', false);
    key('ShiftLeft', false);
    return Math.round(metres);
  }
})();
