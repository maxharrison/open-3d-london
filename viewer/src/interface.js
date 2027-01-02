import { contributionPath } from './contribute.js';
import { about, ARTICLE, card, github, SOURCE } from './about.js';
import { gamepad, names } from './pad.js';
import { searcher } from './search.js';
import { setupUpdates } from './updates.js';

const MODES = [['walk', 'Walk'], ['cycle', 'Cycle'], ['drive', 'Drive'], ['fly', 'Fly']];
// What each button does, for the table in the menu. A pad button goes by its name in pad.js.
const TABLE = [
  ['Everywhere', [
    ['Walk, cycle, drive or fly', '1, 2, 3, 4', '▼'], ['Look around', 'Mouse', 'Right stick'], ['Look behind', 'C', 'r3'],
    ['Camera distance', 'V', 'view'], ['Get in, get out or sit', 'F', 'y'], ['Show the controls', 'H', '▼'], ['Sound', 'M', 'In the Menu'],
    ['Report a fault', 'I', ''], ['Menu', 'Esc', 'menu']]],
  ['Walk', [
    ['Walk', 'W A S D', 'Left stick'], ['Run', 'Shift', 'a'], ['Jump', 'Space', 'x'], ['Crouch, or stand up', 'X', 'b'],
    ['Sit down in a train, or stand up', 'F', 'y'], ['Free camera', 'T', 'In the Menu']]],
  ['Cycle', [
    ['Steer', 'A D', 'Left stick'], ['Pedal', 'W', 'r2'], ['Brake, roll back', 'S', 'l2'], ['Stop', 'Space', 'r1'],
    ['Change bike', 'Q E', '◀ ▶'], ['Start again', 'R', '▲']]],
  ['Drive', [
    ['Steer', 'A D', 'Left stick'], ['Faster', 'W', 'r2'], ['Brake, reverse', 'S', 'l2'], ['Handbrake', 'Space', 'r1'],
    ['Change vehicle', 'Q E', '◀ ▶'], ['Start again', 'R', '▲']]],
  ['Fly', [
    ['Dive, climb', '↑ ↓', 'Left stick'], ['Roll', '← →', 'Left stick'], ['Rudder', 'A D', 'l1 r1'], ['Faster', 'W', 'r2'],
    ['Slower, brake', 'S', 'l2'], ['Wheels: down, up, auto', 'G', 'l3'], ['Flaps', 'B', 'b'], ['Change aircraft', 'Q E', '◀ ▶'], ['Start again', 'R', '▲'],
    ['Free camera', 'T', 'In the Menu']]],
  ['Fly the helicopter', [
    ['Forward, back', 'W S or ↑ ↓', 'Left stick'], ['Turn', 'A D', 'l1 r1'], ['Up, down', 'Space Shift', 'r2 l2'], ['Sideways', '← →', 'Left stick'],
    ['Landing view', 'L', 'b'], ['Change aircraft', 'Q E', '◀ ▶'], ['Start again', 'R', '▲'], ['Free camera', 'T', 'In the Menu']]],
  ['On the map', [
    ['Move', 'Drag, or arrow keys', ''], ['Zoom', 'Scroll, or + −', ''], ['Zoom in at a point', 'Double-click', ''],
    ['Turn and tilt', 'Right-drag, or Shift + arrow keys', ''], ['North to the top', 'N', ''], ['North, straight down', 'R', ''],
    ['Name what is there', 'Click', ''], ['Copy its coordinates', 'Right-click', '']]]
];

// The line at the foot, most important first, because the last ones go where there is no room. Each has the pad button, the key
// and what it does. This is the one of the map. The others come with the figures.
const FREE = [['', 'Drag', 'Move'], ['', 'Scroll', 'Zoom'], ['', 'Right-drag', 'Turn and tilt'], ['', 'Esc', 'Menu'], ['', '1 2 3 4', 'Walk · Cycle · Drive · Fly']];

const LATER = 'Cycling, driving and flying are available on a computer.';

// Everything on the page but the picture: figures, button chips, notes, the picker and the menu.
// The page passes what they do to connect(). The pad reaches all of them without a mouse.
export function setupInterface() {
  const $ = id => document.getElementById(id), body = document.body;
  const modes = $('modes'), chips = $('chips'), note = $('note'), menu = $('menu'), page = menu.firstElementChild;
  let does, pad = false, open = '', waiting = 0, chosen = 0, rows = [], row = 0, beside = -1, grown = false, spot, step = '', before = '', shown = '', chipList = [], fresh = true, flashing, saying, alarm = '', offered = false;

  const set = (element, text) => { if (element.textContent !== text) element.textContent = text; };
  const element = (tag, name, text = '', click) => {
    const made = document.createElement(tag);
    if (name) made.className = name;
    made.textContent = text;
    if (click) made.onclick = click;
    return made;
  };
  // A button by its name on the pad in use, or its key.
  const label = (button, key) => pad ? button.split(' ').map(name => names(pad)[name] ?? name).join(' ') : key;

  // With only a touch screen, people can walk and look around. A key or a controller brings the other ways to travel.
  let touch = !matchMedia('(any-pointer: fine)').matches, helped = false;
  body.toggleAttribute('data-touch', touch);
  function travels() {
    if (!touch) return;
    touch = false;
    delete body.dataset.touch;
    drawModes();
    drawChips();
    if (step === 'how' && open === 'start') ask(step);
    else if (listing()) drawMenu();
  }

  // Remember what the person used last, a pad or the keys, and name its buttons.
  function using(now) {
    const id = now?.id ?? false;
    if (id === (pad?.id ?? false)) return;
    pad = now ? { id } : false;
    if (now) travels();
    drawModes();
    if (open === 'controls') drawControls();
    if (listing()) drawMenu();
    drawChips();
    flash();
  }
  function drawChips() {
    // On the map, a pad has its own help below the ways to travel. A finger has another one.
    const now = touch ? [] : body.dataset.mode ? chipList : pad ? [] : FREE, list = JSON.stringify([now, pad]);
    if (list === shown) return;
    shown = list;
    chips.replaceChildren(...now.map(([button, key, text, keep]) => {
      const chip = element('span', keep ? 'keep' : '');
      chip.append(element('kbd', '', label(button, key)), text);
      return chip;
    }));
  }
  // Show the controls clearly for some seconds, and then paler. The first time, the seconds count once the place has loaded.
  function flash() {
    chips.classList.add('on');
    clearTimeout(flashing);
    if (!fresh) flashing = setTimeout(() => chips.classList.remove('on'), 7000);
  }
  // links are [text, address, whether it opens in a new tab].
  function say(text, long = 3000, links = []) {
    set(note, text);
    for (const [title, address, away] of links) {
      const action = element('a', '', title);
      action.href = address;
      if (away) Object.assign(action, { target: '_blank', rel: 'noopener' });
      note.append(action);
    }
    note.className = 'on';
    clearTimeout(saying);
    saying = setTimeout(() => {
      saying = 0;
      note.className = '';
      for (const action of note.querySelectorAll('a')) action.remove();
    }, long);
  }

  function drawModes() {
    modes.replaceChildren(...MODES.slice(0, touch ? 1 : undefined).map(([mode, title], i) => {
      const box = element('div', i === chosen && (pad || open === 'picker') ? 'chosen' : '');
      const go = element('button', 'go', title, () => start(mode));
      if (!pad && !touch) go.prepend(element('kbd', '', i + 1));
      go.id = mode;
      go.disabled = !does?.able();
      const kind = element('p', 'kind');
      const step = by => () => {
        does.step(mode, by);
        drawModes();
      };
      if (does?.kind(mode)) kind.append(element('button', '', '‹', step(-1)), does.kind(mode), element('button', '', '›', step(1)));
      box.append(go, kind);
      return box;
    }));
    const n = pad && names(pad);
    set($('pickHelp'), n ? `◀ ▶ choose   ▲ ▼ change   ${n.a} go   ` + (open ? `${n.b} back` : `${n.menu} menu`) : '');
  }
  function start(mode) {
    if (open === 'start') return begin(mode);
    close();
    does.go(mode);
  }

  function show(name) {
    if (name === 'controls') before = open;
    if (!open && name) document.exitPointerLock?.();
    open = name;
    if (name) body.dataset.open = name === 'picker' ? name : 'menu';
    else delete body.dataset.open;
    menu.hidden = !name || name === 'picker';
    menu.classList.toggle('wide', name === 'controls');
    menu.classList.toggle('start', name === 'start');
    menu.classList.remove('searching');
  }
  // On a phone, a swipe from the edge goes back. It must not leave the page in the middle of a walk, so there it opens the menu, and
  // from the menu it goes to the start screen. The browser keeps such a step only after a touch.
  let kept = false;
  function keep() {
    if (!touch || kept || !does.places.length) return;
    history.pushState(null, '');
    kept = true;
  }
  addEventListener('popstate', () => {
    if (!kept) return;
    kept = false;
    const searching = menu.classList.contains('searching');
    field.blur();
    if (open && open !== 'start' && !searching) does.leave();
    if (open === 'start' || open && !searching || !open && !body.dataset.mode && !('arriving' in body.dataset)) return openStart();
    openMenu();
    keep();
  });
  // Hold the buttons back from the car, person or plane until they are let go, but not for long. A button can be stuck.
  function close() {
    if (!open) return;
    clearTimeout(resting);
    show('');
    waiting = pad ? performance.now() : 0;
    flash();
    does.resume();
    field.value = '';
    keep();
  }
  function openPicker() {
    chosen = Math.max(0, MODES.findIndex(([mode]) => mode === body.dataset.mode));
    show('picker');
    drawModes();
  }
  // The search field stands above the list of places and the menu. What it finds takes the place of the rows below.
  const field = element('input', 'find'), list = element('div');
  Object.assign(field, { type: 'search', placeholder: 'Search for a street or place', ariaLabel: 'Search for a street or place', autocomplete: 'off', spellcheck: false, enterKeyHint: 'go' });
  let nameList, find, told = '';
  async function loadNames() {
    if (find) return;
    try {
      find = searcher(await (nameList ??= does.names()));
    } catch (error) {
      console.error(error);
      nameList = undefined;
      told = 'The search did not load. Type again to try once more.';
      return drawRows();
    }
    if (field.value) search();
  }
  function search() {
    const searching = field.value.trim();
    if (searching && !find) {
      rows = [];
      told = 'Loading…';
      loadNames();
    } else if (open === 'start') asks.where();
    else rows = searching ? results() : choices();
    row = searching ? 0 : row;
    beside = -1;
    drawRows();
  }
  function results() {
    const { found, note } = find(field.value);
    told = note;
    return found.map(place => {
      const go = () => {
        spot = place;
        does.look(place);
      };
      return [place.title, () => {
        // From the menu, this ends the trip.
        if (open === 'menu') does.leave();
        go();
        show('start');
        ask('how');
      }, , , open === 'start' && go, place.where];
    });
  }
  function openMenu() {
    field.value = '';
    rows = choices();
    row = 0;
    beside = -1;
    show('menu');
    drawMenu();
    keep();
    // Ask the server only now, so that a visit without the menu sends nothing. The chosen row stays the chosen one.
    offered || does.offered().then(yes => {
      offered = yes;
      if (!yes || open !== 'menu' || field.value) return;
      const [title] = rows[row];
      rows = choices();
      row = rows.findIndex(([name]) => name === title);
      drawMenu();
    });
  }
  // play.js has the pages for playing together.
  function playing(what) {
    does.play().then(what, () => drawText('<p>This did not load. Check your connection and try again.</p>'));
  }
  function choices() {
    const mode = body.dataset.mode;
    told = '';
    // Each row runs something, or has values to step through.
    return [
      mode && ['Continue', close],
      // In a train there is no place to come back to.
      !does.aboard() && ['Copy a link to this place' + (does.joined() ? ' and the room' : ''), share],
      offered && ['Play together', () => playing(play => play.open())],
      ['Whole map', () => { close(); does.whole(); }],
      ['Light', 0, does.light, by => does.nextLight(by)],
      mode && ['Camera', 0, does.camera, by => does.nextCamera(by)],
      mode && ['Outfit', 0, does.outfit, does.nextOutfit],
      ['Sound', 0, () => does.muted() ? 'Off' : 'On', () => does.mute()],
      ['Detail', 0, does.detail, by => does.nextDetail(by)],
      !touch && (mode === 'walk' || mode === 'fly') && ['Free camera', () => { close(); does.free(); }],
      mode && mode !== 'walk' && ['Start again', () => { close(); does.restart(); }],
      !touch && ['Controls', () => { show('controls'); drawControls(); }],
      ARTICLE && ['How it was built', () => window.open(ARTICLE, '_blank', 'noopener')],
      CONTRIBUTE && ['Contribute', () => { location.href = contributionPath; }],
      ['About', () => offered ? playing(play => play.about(about)) : drawText(about)],
      // A small map may hold no place, and then has no start screen.
      does.places.length ? ['Back to home', () => { does.leave(); openStart(); }] : mode && ['Back to the map', () => { close(); does.leave(); }]
    ].filter(Boolean);
  }
  // The start screen asks where to go, then how, then with which vehicle. Enter alone walks at Tower Bridge.
  const asks = {
    where() {
      if (find && field.value.trim()) {
        rows = results();
        row = Math.max(0, rows.findIndex(([title, , , , , where]) => title === spot?.title && where === spot.where));
        return;
      }
      told = '';
      const go = place => () => {
        spot = place;
        does.look(place);
      };
      const at = Math.max(0, does.places.indexOf(spot));
      rows = does.places.map(place => [place.title, () => { go(place)(); ask('how'); }, , , go(place)]);
      row = at;
    },
    how() {
      rows = MODES.slice(0, touch ? 1 : undefined).map(([mode, title]) => [title, () => {
        if (mode === 'walk') return begin(mode);
        chosen = MODES.findIndex(([name]) => name === mode);
        ask('vehicle');
      }]);
      // A phone shows the other ways too, in grey.
      const off = touch ? MODES.slice(1).map(([, title]) => [title, () => {}, , , , 'Only on a computer for now', true]) : [];
      rows.push(['Look around freely', close], ...off);
      row = Math.min(chosen, rows.length - 2 - off.length);
    },
    vehicle() {
      const [mode] = MODES[chosen], kinds = does.kinds(mode), now = kinds.indexOf(does.kind(mode));
      rows = kinds.map((kind, i) => [kind, () => {
        does.step(mode, i - now);
        begin(mode);
      }]);
      row = now;
    }
  };
  function ask(what) {
    step = what;
    beside = -1;
    if (what !== 'where') {
      menu.classList.remove('searching');
      keep();
    }
    asks[what]();
    if (what === 'where') rows[row]?.[4]?.();
    drawMenu();
  }
  function begin(mode) {
    close();
    does.start(mode, spot);
  }
  function openStart() {
    field.value = '';
    show('start');
    ask('where');
  }
  // Show the place of a row once the choice rests on it for a moment.
  let resting;
  function rest() {
    clearTimeout(resting);
    const look = open === 'start' && rows[row]?.[4];
    if (look) resting = setTimeout(look, 250);
  }
  const updates = setupUpdates(drawText);
  field.onfocus = loadNames;
  // The keyboard of a phone covers the lower half, so the search gets the whole screen. Before the click, the field would move away
  // from under the finger, and the click would hit what lies there.
  field.onclick = () => {
    if (!touch) return;
    menu.classList.add('searching');
    menu.scrollTop = 0;
    keep();
  };
  field.oninput = search;
  const listing = () => open === 'menu' || open === 'start';
  // The buttons of the card beside the list or the menu. beside is the one that the keys or the pad have chosen, or -1 for the list.
  const buttons = () => ['.card > .copy, .card > a, .card > p a', '.card.grown .more a'].flatMap(which => [...page.querySelectorAll(which)]);
  function mark() {
    page.querySelectorAll('.row').forEach((line, i) => line.classList.toggle('chosen', beside < 0 && i === row));
    buttons().forEach((button, i) => button.classList.toggle('chosen', i === beside));
  }
  // The three lights side by side, for the start screen.
  function lights() {
    const box = element('div', 'lights'), now = does.lights.indexOf(does.light());
    box.append(...does.lights.map((title, i) => {
      const button = element('button', i === now ? 'on' : '', title, () => {
        does.nextLight(i - now);
        drawMenu();
      });
      button.ariaPressed = i === now;
      return button;
    }));
    return box;
  }
  function drawRows() {
    list.replaceChildren(...rows.map(([title, run, value, step, , where, off], i) => {
      const line = element('div', off ? 'row off' : 'row');
      const act = by => () => {
        row = i;
        step(by);
        drawMenu();
      };
      const button = element('button', '', title, run || act(1));
      button.disabled = !!off;
      if (where) button.append(element('small', '', where));
      line.append(button);
      if (value) {
        const values = element('span');
        values.append(element('button', '', '‹', act(-1)), element('output', '', value()), element('button', '', '›', act(1)));
        line.append(values);
      }
      // New rows can come up under a pointer that rests, and must not take the choice.
      line.onpointermove = e => {
        if (row === i && beside < 0 || !e.movementX && !e.movementY) return;
        row = i;
        beside = -1;
        mark();
        rest();
      };
      return line;
    }), told ? element('p', 'told', told) : '');
    mark();
  }
  function drawMenu() {
    const typing = document.activeElement === field, head = element('div', 'head');
    if (open === 'start') {
      const title = { where: 'Open 3D London', how: spot?.title, vehicle: `${MODES[chosen][1]} · ${spot?.title}` }[step];
      if (step !== 'where') head.append(element('button', 'back', '‹ Back', back));
      head.append(element('h1', '', title));
      if (step === 'where') head.lastChild.insertAdjacentHTML('beforeend', github);
      if (step === 'where') head.append(element('p', 'intro', touch ? 'An open 3D model of London, made with AI from open data. Walk through it here. On a computer, you can also cycle, drive and fly.'
        : 'An open 3D model of London, made with AI from open data. Walk, cycle, drive or fly around it.'),
        element('p', 'intro goal', 'The goal is to model London accurately enough to build on. For now it is something fun to play with. One day it could be the base for games, films or simulations.'));
      const ask = element('div', 'ask');
      ask.append(element('p', '', { where: 'Where do you want to go?', how: 'How do you want to go?', vehicle: 'With which one?' }[step]));
      if (step === 'where') ask.append(lights());
      head.append(ask);
    }
    if (does.names && (open === 'menu' || step === 'where')) head.append(field);
    drawRows();
    page.replaceChildren(head, list, element('p', 'help', pad ? `▲ ▼ choose   ◀ ▶ change   ${names(pad).a} go   ${names(pad).b} back` : touch ? '' : open === 'start' ? `↑ ↓ choose   Enter go   Esc ${step === 'where' ? 'look around' : 'back'}` : '↑ ↓ choose   ← → change   Enter go   Esc back'));
    if (card && (open === 'menu' || step === 'where')) {
      const box = element('div', 'card' + (grown ? ' grown' : ''));
      box.innerHTML = card;
      const button = box.querySelector('.copy'), copies = () => { button.onclick = () => copy(button, box.querySelector('pre')); };
      if (grown) {
        button.textContent = 'Copy prompt';
        copies();
      } else button.onclick = () => {
        grown = true;
        box.classList.add('grown');
        button.textContent = 'Copy prompt';
        // A double click must not copy.
        button.onclick = null;
        setTimeout(() => {
          copies();
          // On a phone it grows out of sight.
          box.scrollIntoView({ block: 'end' });
        }, 400);
      };
      page.append(box);
    }
    if (open === 'start' && step === 'where') page.append(updates);
    mark();
    // Whoever types goes on typing.
    if (typing) field.focus();
    page.querySelector('.chosen')?.scrollIntoView({ block: 'nearest' });
  }
  function drawControls() {
    const known = pad || { id: 'playstation' };
    page.replaceChildren(element('button', 'back', '‹ Back', back), ...TABLE.map(([title, list]) => {
      const table = element('table'), head = element('tr'), buttons = list.some(([, , button]) => button);
      head.append(element('th', '', title), element('th', '', 'Keys'), element('th', '', buttons ? 'Controller' : ''));
      table.append(head, ...list.map(([what, key, button]) => {
        const line = element('tr');
        const named = button.split(' ').map(name => names(known)[name] ?? name).join(' ');
        line.append(element('td', '', what), element('td', '', key), element('td', '', named));
        return line;
      }));
      return table;
    }));
    menu.scrollTop = 0;
  }
  function drawText(content) {
    show('controls');
    const text = element('div', 'about');
    if (content.nodeType) text.append(content);
    else text.innerHTML = content;
    page.replaceChildren(element('button', 'back', '‹ Back', back), text);
    menu.scrollTop = 0;
  }
  // Copy the prompt, or select it for the person to copy.
  let copied;
  async function copy(button, box) {
    const later = time => { copied = setTimeout(() => { button.textContent = 'Copy prompt'; }, time); };
    clearTimeout(copied);
    try {
      await navigator.clipboard.writeText(box.textContent);
      button.textContent = 'Copied ✓';
      later(2000);
    } catch {
      getSelection().selectAllChildren(box);
      button.textContent = /mac/i.test(navigator.platform) ? 'Press ⌘C' : 'Press Ctrl+C';
      later(10000);
    }
  }
  async function share() {
    const link = does.link();
    try {
      await navigator.clipboard.writeText(link);
      rows.find(([, run]) => run === share)[0] = 'Link copied ✓';
      drawMenu();
    } catch {
      report(link);
    }
  }
  // Text for the person to copy.
  function report(text) {
    show('controls');
    page.replaceChildren(element('button', 'back', '‹ Back', back), element('button', 'back', 'Copy', () => {
      navigator.clipboard.writeText(text).then(() => say('Copied'), () => getSelection().selectAllChildren(page.lastChild));
    }), element('pre', '', text));
  }
  function back() {
    if (open === 'controls' && before === 'start') {
      show('start');
      drawMenu();
    } else if (open === 'controls') openMenu();
    else if (listing() && field.isConnected && field.value) {
      field.value = '';
      if (open === 'menu') openMenu();
      else ask('where');
    } else if (open === 'start' && step !== 'where') ask(step === 'how' ? 'where' : 'how');
    else close();
  }
  // Move through what is open, or through the start page.
  function move(across, down) {
    if (open === 'controls') menu.scrollBy(0, down * 160);
    else if (listing() && rows.length) {
      // To the right is the card, but in a row with values, right and left change those.
      const last = buttons().length - 1;
      if (last >= 0 && (beside >= 0 || across > 0 && !rows[row][3])) {
        beside = Math.min(last, beside + (across || down));
        // Enter must reach the chosen button, not the one that the mouse clicked before.
        document.activeElement.blur();
        mark();
        return page.querySelector('.chosen').scrollIntoView({ block: 'nearest' });
      }
      if (down) row = (row + down + rows.length) % rows.length;
      else rows[row][3]?.(across);
      drawMenu();
      if (down) rest();
    } else if (!listing()) {
      if (across) chosen = (chosen + across + MODES.length) % MODES.length;
      else does.step(MODES[chosen][0], down);
      drawModes();
    }
  }
  function enter() {
    if (listing()) {
      if (beside >= 0) buttons()[beside].click();
      else if (rows[row]?.[1]) rows[row][1]();
      else move(1, 0);
    } else if (open !== 'controls' && does.able()) start(MODES[chosen][0]);
  }

  let held = [], tilted = false, polling;
  function poll() {
    const now = gamepad();
    polling = now && requestAnimationFrame(poll);
    if (!now) {
      held = [];
      waiting = 0;
      return using();
    }
    const [x = 0, y = 0] = now.axes, down = now.buttons.map(button => button.pressed), tap = i => down[i] && !held[i];
    if (down.some((on, i) => on && !held[i]) || now.axes.some(value => Math.abs(value) > .35)) using(now);
    if (waiting && (!down.some(Boolean) || performance.now() - waiting > 1000)) waiting = 0;
    const tilt = Math.max(Math.abs(x), Math.abs(y)) > (tilted ? .35 : .65), flick = tilt && !tilted;
    tilted = tilt;
    const free = open || !body.dataset.mode;
    if (does && free) {
      const wide = Math.abs(x) > Math.abs(y);
      if (tap(14) || (flick && wide && x < 0)) move(-1, 0);
      else if (tap(15) || (flick && wide && x > 0)) move(1, 0);
      else if (tap(12) || (flick && !wide && y < 0)) move(0, -1);
      else if (tap(13) || (flick && !wide && y > 0)) move(0, 1);
      else if (tap(0)) {
        enter();
        waiting = performance.now();
      } else if (open && (tap(1) || tap(9))) back();
      else if (tap(9)) openMenu();
    } else if (does && !waiting) {
      if (tap(13)) openPicker();
      else if (tap(9)) openMenu();
    }
    held = down;
  }
  function listen() {
    if (!polling) poll();
  }
  addEventListener('gamepadconnected', listen);
  // Drawing the list anew between the press and the release would lose the click.
  addEventListener('click', () => using());
  addEventListener('keydown', e => {
    if (e.target.closest?.('#together')) return;
    if (!does || e.metaKey || e.ctrlKey || e.altKey || e.code === 'Tab' || e.target.closest?.('.updates, .play')) return;
    // The search field keeps all keys but these. A phone has them too, so they say nothing about a computer.
    if (e.target === field) {
      const act = { ArrowUp: () => move(0, -1), ArrowDown: () => move(0, 1), Enter: enter, Escape: back }[e.key];
      if (!act || e.isComposing) return;
      act();
      e.preventDefault();
      e.stopImmediatePropagation();
      return;
    }
    using();
    travels();
    // Let the keys reach the links and buttons of a page in the menu.
    if ((open === 'controls' || e.target.closest?.('.card, .mark, .lights')) && (e.code === 'Enter' || e.code === 'Space')) return;
    const mode = MODES[['Digit1', 'Digit2', 'Digit3', 'Digit4'].indexOf(e.code)]?.[0];
    const arrow = { ArrowLeft: [-1, 0], ArrowRight: [1, 0], ArrowUp: [0, -1], ArrowDown: [0, 1] }[e.code];
    if (mode) {
      if (!e.repeat && (open === 'start' || does.able())) start(mode);
    } else if (e.code === 'Escape') {
      if (open) back();
      else openMenu();
    } else if (e.code === 'KeyM' && !e.repeat) {
      does.mute();
      if (open === 'menu') drawMenu();
      else say(does.muted() ? 'Sound off' : 'Sound on');
    } else if (e.code === 'KeyH' && !open) flash();
    else if (e.code === 'KeyI' && !open && !e.repeat) $('fault').click();
    else if (open && arrow) move(...arrow);
    else if (open && (e.code === 'Enter' || e.code === 'Space')) {
      if (!e.repeat) enter();
    } else if (!open) return;
    e.preventDefault();
    e.stopImmediatePropagation();
  }, true);
  // While another thumb is down, a phone sends no click. Otherwise it does, and that one could hit the menu that has just opened.
  for (const [id, run] of [['open', openMenu], ['leave', () => does.leave()]]) {
    $(id).onclick = run;
    $(id).onpointerup = e => { if (e.pointerType === 'touch' && !e.isPrimary) run(); };
  }
  $('later').textContent = LATER;
  // Open the form for a fault on GitHub, with the place filled in.
  const fault = $('fault');
  fault.hidden = !SOURCE;
  fault.onclick = () => { fault.href = `${SOURCE}/issues/new?template=report-a-fault.yml&where=${encodeURIComponent(does.where())}`; };
  // A click beside the list goes to the map.
  menu.onclick = e => { if (open === 'start' && e.target === menu) close(); };

  return {
    connect(actions) {
      does = actions;
      drawModes();
      drawChips();
      listen();
    },
    get names() { return pad && names(pad); },
    // Nothing moves behind the picker or the menu.
    get paused() { return Boolean(open || waiting && performance.now() - waiting < 1000); },
    get open() { return open; },
    get touch() { return touch; },
    // Say once how two thumbs walk, until somebody has tried.
    help() {
      if (!touch || helped) return;
      helped = true;
      const text = 'Left thumb to walk, farther to run. Right thumb to look.';
      say(text, 60000);
      addEventListener('pointerup', () => { if (note.textContent === text) say(text, 1000); }, { once: true });
    },
    openMenu, openStart, close, say, flash, report, text: drawText, link: () => does.link(),
    ready(able) {
      for (const button of modes.querySelectorAll('.go')) button.disabled = !able;
    },
    status(text) { set($('status'), text); },
    rate(text) { set($('rate'), text); },
    // All of this view has loaded.
    loaded() {
      if (!fresh) return;
      fresh = false;
      flash();
    },
    // Take the page to walk, cycle, drive, fly or back to the start.
    enter(mode) {
      if (mode === body.dataset.mode) return flash();
      if (mode) body.dataset.mode = mode;
      else delete body.dataset.mode;
      alarm = '';
      if (!saying) note.className = '';
      listen();
      drawModes();
      drawChips();
      fresh = true;
      flash();
    },
    // Show the figures of this moment. warning is what the person has to know now, and otherwise empty. act is what F does here, in large
    // letters, and low says whether the person crouches.
    show({ speed, height, climb = 0, hint = '', warning = '', steep = false, act = '', low = false }, list) {
      const doing = $('act'), key = touch ? '' : label('y', 'F');
      doing.hidden = !act;
      if (act && doing.dataset.text !== key + act) {
        doing.dataset.text = key + act;
        doing.replaceChildren(...key ? [element('kbd', '', key)] : [], act);
      }
      set($('low'), low ? 'Stand' : 'Crouch');
      set($('speed'), speed === undefined ? '' : String(Math.round(speed * 3.6)));
      set($('unit'), speed === undefined ? '' : 'km/h');
      set($('height'), height === undefined ? '' : String(Math.round(height)));
      set($('climb'), height === undefined ? '' : 'm ' + (climb > 0 ? '▲' : climb < 0 ? '▼' : ''));
      set($('hint'), hint);
      $('hud').className = steep ? 'alarm' : '';
      if (warning !== alarm) {
        alarm = warning;
        if (warning) {
          clearTimeout(saying);
          saying = 0;
          set(note, warning);
        }
        note.className = warning ? 'on alarm' : '';
      }
      chipList = list;
      drawChips();
    }
  };
}
