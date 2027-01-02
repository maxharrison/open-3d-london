import * as THREE from 'three';
import { aircraft, buildAircraft } from './aircraft.js';
import { bikes } from './cycle.js';
import { detail } from './detail.js';
import { createDriver } from './driver.js';
import { LEAVE } from './guests.js';
import { helicopter } from './helicopter.js';
import { buildHelicopter } from './helicopter-shape.js';
import { createPerson, outfits } from './person.js';
import { RATE, SIZE, readState, writeState } from './state.js';
import { CARS } from './train-shape.js';
import { buildVehicle, vehicles } from './vehicles.js';

// Other people in the same room, for whoever has the secret link, and for guests in a public room. play.js is the way in for those.
// Each page says where its own person is. It draws the others a moment in the past, between two places that it knows. BEHIND and KEEP are in milliseconds.
const BEHIND = 180, KEEP = 2000, SIT = .1;
const COLOURS = ['#c2410c', '#1d6fb8', '#15803d', '#a21caf', '#b91c1c', '#0f766e', '#6d28d9', '#a16207'];
// IDs keep their places for pages still open on an earlier viewer.
const KINDS = { none: 1, walk: 1, cycle: bikes.length, drive: Math.max(...vehicles.map(spec => spec.id)) + 1,
  fly: helicopter.id + 1, ride: CARS };
const { clamp } = THREE.MathUtils;

// Seat somebody in an aircraft. The hands rest on the yoke.
function pilot({ cabin, seat }) {
  const { person, dress, steer } = createDriver();
  cabin.add(person);
  steer(seat, 0);
  return { dress };
}

const makers = {
  walk() {
    const { person, animate, dress } = createPerson();
    return { object: person, dress, animate: (dt, moved, { air, pose }) => animate(dt, air ? 0 : moved / (dt || 1), air ? 0 : moved, air, () => 0, pose) };
  },
  cycle(kind) {
    const group = new THREE.Group(), model = bikes[kind].make(), part = name => model.getObjectByName(name), { person, ride, dress } = createPerson();
    const { saddle, gripRight, gripLeft, wheelRadius } = model.userData, steer = part('steer'), crank = part('crank'), pedals = [part('pedalRight'), part('pedalLeft')], stand = part('stand');
    const wheels = [part('frontWheel'), part('rearWheel')], hips = new THREE.Vector3(), palms = [new THREE.Vector3(), new THREE.Vector3()], feet = [0, 1].map(() => ({ ball: new THREE.Vector3(), tilt: 0 }));
    let angle = 0;
    group.add(model, person);
    if (stand) stand.rotation.x = 0;
    return { object: group, dress, animate(dt, moved, { turn }) {
      angle += moved / wheelRadius / 2.4;
      steer.rotation.y = turn;
      crank.rotation.x = angle;
      for (const pedal of pedals) pedal.rotation.x = -angle;
      for (const wheel of wheels) wheel.rotation.x += moved / wheelRadius;
      group.updateMatrixWorld(true);
      pedals.forEach((pedal, i) => {
        group.worldToLocal(pedal.getWorldPosition(feet[i].ball));
        feet[i].tilt = .16 - .14 * (i ? -1 : 1) * Math.cos(angle);
      });
      [gripRight, gripLeft].forEach((grip, i) => group.worldToLocal(steer.localToWorld(palms[i].copy(grip))));
      hips.copy(saddle).y += SIT;
      ride(hips, palms, feet, turn);
    } };
  },
  drive(kind) {
    // A page still open on the earlier viewer can send the retired sports car ID.
    const spec = vehicles.find(spec => spec.id === kind) ?? vehicles.at(-1), { car, cabin, spin, simple } = buildVehicle(spec), { person, dress, steer } = createDriver();
    cabin.add(person);
    return { object: car, dress, animate(dt, moved, { turn }, far) {
      spin(turn, moved);
      simple(far || detail.simple);
      if (cabin.visible) steer(spec.seat, 2.8 * turn);
    } };
  },
  fly(kind) {
    // Older viewers can still send the IDs of the retired helicopters.
    if (kind >= 3) {
      const { craft, animate, ...rest } = buildHelicopter();
      return { object: craft, ...pilot(rest), animate(dt, moved, state, far) {
        rest.simple(far || detail.simple);
        animate(dt, 1, 0, 0);
      } };
    }
    // A page still open on the earlier viewer can send the retired Fighter ID.
    const { plane, animate, ...rest } = buildAircraft(aircraft.find(spec => spec.id === kind) ?? aircraft[0]);
    return { object: plane, ...pilot(rest), animate(dt, moved, { air }, far) {
      rest.simple(far || detail.simple);
      animate(dt, { roll: 0, pitch: 0, rudder: 0, flaps: 0, steer: 0 }, air ? 0 : 1, air ? 0 : moved, .7);
    } };
  }
};

// mine is what this person looks like now, and visit goes to the place of another one. parts.ui is for play.js.
export function setupTogether(parts) {
  const query = new URLSearchParams(location.search), online = location.protocol !== 'file:', key = online && query.get('play');
  let room = key ? openRoom(parts, { key }) : undefined, outfit = 0, offer, play;
  const together = {
    wear(index) {
      outfit = index;
      room?.wear(index);
    },
    get query() { return room?.query; },
    get joined() { return Boolean(room?.joined); },
    get people() { return room?.people ?? []; },
    update(now) { room?.update(now); },
    // Everything about public rooms is a file of its own, which loads only for whoever asks for it. The server says whether there
    // is anything to ask for.
    offered: () => offer ??= key || !online ? Promise.resolve(false) : fetch('/account').then(({ status }) => status === 200, () => false),
    play: () => play ??= import(location.origin + '/play.js').then(({ setupPlay }) => setupPlay({ ...parts, together }), error => {
      play = undefined;
      throw error;
    }),
    enter(guest) {
      room?.leave();
      room = openRoom(parts, { guest });
      if (outfit) room.wear(outfit);
      return room;
    },
    leave() {
      room?.leave();
      room = undefined;
    }
  };
  // Whoever comes from the email, from Stripe or through the link of a friend goes on where they were.
  if (query.has('together') || query.has('room')) together.offered().then(yes => yes && together.play()).then(play => play && play.open(), () => {});
  return together;
}

// key is the secret of the test room. guest has the name of a public room, what runs after each change, and what runs when the
// server has closed the door.
function openRoom({ scene, camera, redraw, prepare, origin, mine, visit, trains }, { key, guest }) {
  const people = new Map(), names = document.createElement('div'), panel = document.createElement('form'), buffer = new ArrayBuffer(SIZE), view = new DataView(buffer);
  const spot = new THREE.Vector3(), before = new THREE.Vector3(), way = new THREE.Vector3(), back = new THREE.Quaternion();
  // The time of the server minus that of this page, in milliseconds, and how long the answer took that says so.
  let ahead, trip = Infinity, asked = 0;
  let socket, joined = Boolean(guest), opened = false, over = false, timers = [], turn = 0, last = 0, sent, old, spoken = 0, outfit = 0;
  names.id = 'names';
  panel.id = 'together';
  panel.innerHTML = '<input maxlength="16" placeholder="Your name" aria-label="Your name" autocomplete="off"><button>Play together</button><span role="status"></span><small><kbd>Tab</kbd>Go to the next</small><div></div><p>The others see this name and where you are. The server passes that on, and keeps nothing.</p>';
  const [input, button, status, , list, note] = panel.children;
  document.querySelector('canvas:not(#minimap canvas)').after(names);
  document.body.append(panel);
  // A link to a place starts the walk at once, and then the mouse cannot click on the field.
  if (guest) join();
  else input.focus();
  for (const kind of ['keydown', 'keyup']) panel.addEventListener(kind, e => e.stopPropagation());
  panel.addEventListener('submit', e => {
    e.preventDefault();
    button.blur();
    if (joined) return navigator.clipboard.writeText(guest ? guest.link() : location.href.split('#')[0]).then(() => { button.textContent = 'Copied'; });
    join();
  });
  function join() {
    joined = true;
    input.hidden = note.hidden = true;
    button.textContent = 'Copy link';
    connect();
    timers = [setInterval(speak, 1000 / RATE), setInterval(ask, 10000)];
  }
  // While the mouse looks around, it cannot click. Tab goes to one person after the other.
  function next(e) {
    // In the menu of a guest, Tab goes from button to button.
    if (e.code !== 'Tab' || !people.size || guest && document.body.dataset.open) return;
    e.preventDefault();
    go([...people.values()][turn++ % people.size]);
  }
  addEventListener('keydown', next);
  function go(person) {
    const state = person.states.at(-1);
    if (state && state.way !== 'none') visit(state, () => person.states.at(-1)?.spot);
  }

  function connect() {
    let wait = 1000 + 2000 * Math.random(), text = 'Connecting again…';
    status.textContent = 'Connecting…';
    socket = new WebSocket(`${location.origin.replace('http', 'ws')}/play?${guest ? 'room=' + (guest.room ?? '') : 'key=' + encodeURIComponent(key)}`);
    socket.binaryType = 'arraybuffer';
    socket.onopen = () => {
      opened = true;
      sent = undefined;
      if (!guest) socket.send(input.value);
      ask();
      if (outfit) wear(outfit);
    };
    socket.onmessage = ({ data }) => {
      if (typeof data !== 'string') return hear(data);
      const { full, meet = [], gone, now, dress, outfit, you, room, moved, parted } = JSON.parse(data);
      if (now) return set(now);
      if (parted) return guest?.parted(parted);
      if (you) Object.assign(guest, { you, room, moved });
      if (dress) return change(people.get(dress), outfit);
      if (full) [wait, text] = [10000, `Full, with ${full} people. Trying again…`];
      meet.forEach(add);
      remove(gone);
      show();
    };
    socket.onclose = ({ code }) => {
      if (over) return;
      for (const id of people.keys()) remove(id);
      show();
      status.textContent = opened || guest ? text : 'No connection. Is the link complete?';
      if (code !== LEAVE) timers[2] = setTimeout(connect, wait);
      guest?.closed(code);
    };
  }
  // Trains run by the time of the server. The quickest answer is the best one, unless a later one shows that it is wrong, such as
  // after a computer has slept.
  function ask() {
    if (socket.readyState !== WebSocket.OPEN) return;
    asked = performance.now();
    socket.send('?');
  }
  function set(now) {
    const took = performance.now() - asked, found = now + took / 2 - performance.now();
    if (took > trip && Math.abs(found - ahead) < (took + trip) / 2) return;
    if (ahead === undefined) trains.share(() => (performance.now() + ahead) / 1000);
    [ahead, trip] = [found, took];
  }
  // Rooms and pages from before the outfits ignore this.
  function wear(index) {
    outfit = index;
    if (socket?.readyState === WebSocket.OPEN) socket.send('outfit ' + outfit);
  }
  // A newer page can have outfits that this one does not know.
  function change(person, outfit) {
    if (!person) return;
    person.outfit = outfits[outfit] ? outfit : 0;
    for (const { dress } of person.models.values()) dress?.(person.outfit);
    redraw();
  }
  function add({ id, name, outfit }) {
    const label = document.createElement('p'), colour = COLOURS[id % COLOURS.length];
    label.style.background = colour;
    label.hidden = true;
    names.append(label);
    people.set(id, { name, label, colour, states: [], models: new Map(), offset: Infinity });
    change(people.get(id), outfit);
  }
  function remove(id) {
    const person = people.get(id);
    if (!person) return;
    people.delete(id);
    person.label.remove();
    for (const { object } of person.models.values()) {
      object.removeFromParent();
      object.traverse(({ geometry, material }) => {
        geometry?.dispose();
        for (const one of [material ?? []].flat()) one.dispose();
      });
    }
    redraw();
  }
  function show() {
    status.textContent = people.size ? `${people.size + 1} here` : 'Nobody else is here yet';
    guest?.changed();
    list.replaceChildren(...[...people.values()].map(person => {
      const to = document.createElement('button');
      to.type = 'button';
      // The name comes from somebody else, so it is only ever text.
      to.textContent = person.name;
      to.title = 'Go to ' + person.name;
      to.style.background = person.colour;
      to.onclick = () => {
        to.blur();
        go(person);
      };
      return to;
    }));
  }

  // One message has the news of everybody who moved: the number of a person, and a state.
  function hear(data) {
    const now = performance.now(), read = new DataView(data);
    for (let at = 0; at < data.byteLength; at += 2 + SIZE) {
      const person = people.get(read.getUint16(at)), state = readState(read, at + 2);
      if (!person || !(state.kind < KINDS[state.way])) continue;
      state.q = new THREE.Quaternion(...state.q).normalize();
      state.x -= origin[0];
      state.z = origin[1] - state.z;
      // The fastest message shows how far the clocks are apart.
      person.offset = Math.min(person.offset + .05, now - state.time);
      if (state.time <= person.states.at(-1)?.time) continue;
      person.states.push(state);
      while (person.states.length > 2 && person.states[1].time < now - person.offset - KEEP) person.states.shift();
    }
    redraw();
  }
  function speak() {
    if (socket.readyState !== WebSocket.OPEN) return;
    const now = performance.now(), shape = mine(), { position: { x, y, z }, quaternion: q } = shape ? shape.object : scene;
    const state = { way: 'none', kind: 0, air: false, turn: 0, ...shape, x: origin[0] + x, y, z: origin[1] - z, q };
    writeState(view, { ...state, time: 0 });
    const text = new Uint8Array(buffer).join();
    // Say it now and then without a change too, for whoever is new.
    if (text === sent && now - spoken < 2000) return;
    // After a rest, say first that it lasted until now. Otherwise the others would see a slow slide.
    if (sent && text !== sent && now - spoken > 1500 / RATE) {
      new Uint8Array(buffer).set(old);
      view.setFloat64(24, now - 1000 / RATE);
      socket.send(buffer);
    }
    writeState(view, { ...state, time: now });
    socket.send(buffer);
    old = new Uint8Array(buffer.slice());
    sent = text;
    spoken = now;
  }

  // Put one person where they were a moment ago. Return whether they move.
  function pose(person, now, dt) {
    const { states, models } = person, at = now - person.offset - BEHIND;
    if (!states.length) return;
    let i = states.length - 1;
    while (i && states[i].time > at) i--;
    const a = person.now = states[i], b = states[i + 1] ?? a, t = a === b ? 0 : clamp((at - a.time) / (b.time - a.time), 0, 1), name = a.spot ? 'walk0' : a.way + a.kind;
    if (person.shown !== name) {
      models.get(person.shown)?.object.removeFromParent();
      person.shown = name;
      person.fresh = true;
      if (a.way !== 'none' && !models.has(name)) {
        const model = a.spot ? makers.walk() : makers[a.way](a.kind);
        model.dress?.(person.outfit);
        models.set(name, model);
        prepare(model.object).then(() => {
          model.ready = true;
          redraw();
        });
      }
    }
    const model = models.get(name), object = person.object = model?.ready ? model.object : undefined;
    if (!object) return;
    if (!object.parent) scene.add(object);
    before.copy(object.position);
    object.position.set(a.x + (b.x - a.x) * t, a.y + (b.y - a.y) * t, a.z + (b.z - a.z) * t);
    object.quaternion.copy(a.q).slerp(b.q, t);
    // A jump to another place is no movement.
    way.subVectors(object.position, before);
    // In a train, the car carries the person, and only steps in the car count.
    const spot = a.spot && { ...a.spot }, { spot: next } = b;
    if (spot && next && next.row === spot.row && next.number === spot.number && next.car === spot.car) for (const axis of 'xyz') spot[axis] += (next[axis] - spot[axis]) * t;
    const ride = spot && trains.spot(spot);
    if (ride) {
      object.position.copy(ride.point);
      object.quaternion.setFromAxisAngle(camera.up, ride.yaw);
      way.set(spot.x - (person.spot?.x ?? spot.x), 0, spot.z - (person.spot?.z ?? spot.z));
    }
    person.spot = spot;
    let moved = person.fresh || way.length() > 20 ? 0 : way.length();
    person.fresh = false;
    if (a.way !== 'walk' && !spot && way.applyQuaternion(back.copy(object.quaternion).invert()).z < 0) moved = -moved;
    const far = object.position.distanceTo(camera.position);
    if (far < 600) model.animate(dt, moved, a, far > 60);
    return a !== b || a.way === 'fly' || Boolean(ride);
  }
  function name({ name, label, object, now }) {
    label.hidden = true;
    if (!object) return;
    spot.copy(object.position).y += now.way === 'fly' ? 3.4 : 2.15;
    const far = spot.distanceTo(camera.position), ahead = way.subVectors(spot, camera.position).dot(camera.getWorldDirection(before)) > 0;
    spot.project(camera);
    if (!ahead || Math.abs(spot.x) > 1.1 || Math.abs(spot.y) > 1.1) return;
    label.hidden = false;
    label.textContent = name + (far > 950 ? ` · ${(far / 1000).toFixed(1)} km` : far > 150 ? ` · ${Math.round(far / 10) * 10} m` : '');
    label.style.transform = `translate(${(spot.x + 1) / 2 * innerWidth}px, ${(1 - spot.y) / 2 * innerHeight}px) translate(-50%, -100%)`;
  }
  return {
    wear,
    // What the address needs to let somebody in.
    get query() { return guest ? '?room=' + guest.room : '?play=' + encodeURIComponent(key); },
    get joined() { return joined; },
    get people() { return [...people.values()].filter(({ object }) => object); },
    get others() { return [...people].map(([id, { name, colour }]) => ({ id, name, colour })); },
    // Stop seeing a person, with a reason to report them or without one.
    part(id, reason) { socket.send(reason ? `report ${id} ${reason}` : 'hide ' + id); },
    go: id => go(people.get(id)),
    leave() {
      over = true;
      timers.forEach(clearTimeout);
      socket?.close();
      removeEventListener('keydown', next);
      for (const id of people.keys()) remove(id);
      names.remove();
      panel.remove();
    },
    // Move the others for one picture.
    update(now) {
      const dt = Math.min(.1, (now - last) / 1000);
      last = now;
      for (const person of people.values()) {
        if (pose(person, now, dt)) redraw();
        name(person);
      }
    }
  };
}
