import * as THREE from 'three';
import { createFoldingBike } from './bikes/folding.js';
import { createHireBike } from './bikes/hire.js';
import { gamepad, press, setupBoom, setupLook, squeeze, stick } from './pad.js';
import { createPerson } from './person.js';
import { openSound, resumeSound } from './sound.js';

const { clamp, damp } = THREE.MathUtils;
// Half the width and length for collisions, how high a wall has to be to stop the bike, and the height of the rider's head.
const BODY = [.28, .82], KERB = .4, HEAD = 1.8;
// What a wheel climbs or drops at once, and how much higher one wheel can stand than the other.
const STEP = .3, STEEP = .42;
// The way the cranks stand while the right foot waits on its pedal.
const READY = .87;

// How each bike rides. start is the strongest push in m/s² and power is that of the legs and the motor in watts for each
// kilogram, which fades out just below limit in m/s. drag grows with the square of the speed. lean is the steepest lean in a curve and lock how far
// the bar turns, both in radians. hand is how fast the bar answers. slant is the lean of the bike with nobody on it.
export const bikes = [
  { name: 'Hire bike', make: createHireBike, motor: true, start: 2.7, power: 6.8, limit: 7.2, drag: .005, lean: .5, lock: .75, hand: 7, slant: .05 },
  { name: 'Folding bike', make: createFoldingBike, motor: false, start: 2.1, power: 3.8, limit: 5.9, drag: .006, lean: .56, lock: .85, hand: 10, slant: .12 }
];

export function setupCycling({ renderer, scene, camera, controls, redraw, groundMeshes, world, arrive, driving, getOff, ui }) {
  const look = setupLook(-.95, .5), boom = setupBoom(world);
  const { person, ride, dress } = createPerson();
  const bike = new THREE.Group();
  bike.add(person);
  const models = bikes.map(({ make }) => {
    const model = make(), part = name => model.getObjectByName(name);
    bike.add(model);
    return { model, ...model.userData, steer: part('steer'), front: part('frontWheel'), rear: part('rearWheel'), crank: part('crank'),
      stand: part('stand'), pedals: [part('pedalRight'), part('pedalLeft')] };
  });
  let spec = bikes[0], parts = models[0];
  function show() {
    for (const { model } of models) model.visible = model === parts.model;
  }
  show();

  // Where the bike is, halfway between its wheels. heights are those of the ground under the front and the rear wheel, and
  // shown follows them a little behind, to soften kerbs.
  const pos = new THREE.Vector3(), heights = [0, 0], shown = [0, 0];
  const eye = new THREE.Vector3(), aim = new THREE.Vector3(), before = new THREE.Vector3();
  const hips = new THREE.Vector3(), palms = [new THREE.Vector3(), new THREE.Vector3()], foot = new THREE.Vector3();
  const feet = [0, 1].map(() => ({ ball: new THREE.Vector3(), tilt: 0 }));
  let active = false, quiet = false;
  let start, frame, last, yaw = 0, speed, hand, wheel, lean, slope, crank, waits, motor, shake, view, distance, resting;

  // Stairs, water and an edge stop a wheel. y is the height of the ground beside it.
  const barred = (x, z, y) => world.height(x, z, y, .5) === undefined || world.stairs(x, z, y) || world.floor(x, z, y + .5)?.wet;
  // Can the bike stand here? Both wheels need ground, about level, with nothing too low above. way is 1 for a ride forward and
  // -1 for one back. The tyre at that end stops short of what bars it, but if it is already over that, the bike can still get
  // away. Return the heights under both wheels, or nothing.
  function place(x, z, angle, way) {
    const dx = Math.sin(angle), dz = Math.cos(angle), half = parts.wheelbase / 2, end = way * (half + .7 * parts.wheelRadius);
    const front = world.height(x + dx * half, z + dz * half, heights[0], STEP), rear = world.height(x - dx * half, z - dz * half, heights[1], STEP);
    if (front === undefined || rear === undefined || Math.abs(front - rear) > STEEP) return;
    if (barred(x + dx * half, z + dz * half, front) || barred(x - dx * half, z - dz * half, rear)) return;
    const near = way > 0 ? front : rear;
    if (way && barred(x + dx * end, z + dz * end, near) && !barred(pos.x + Math.sin(yaw) * end, pos.z + Math.cos(yaw) * end, near)) return;
    const middle = (front + rear) / 2;
    if (!(world.ceiling(x, z, middle + 1) < middle + HEAD)) return [front, rear];
  }
  const touching = (x, z, angle) => world.pushOut(x, z, angle, ...BODY, pos.y + KERB, pos.y + HEAD);
  // Take a place that is known, if the bike fits there.
  function fits({ x, y, z, heading }) {
    world.prepare(aim.set(x, y, z));
    // The model of a bridge can have a second surface under its road.
    const ground = world.height(x, z, y, 3, true) ?? world.height(x, z, y, 3);
    if (ground === undefined) return;
    heights.fill(ground);
    pos.set(x, ground, z);
    yaw = heading;
    if (place(x, z, heading, 0) && !touching(x, z, heading).hits.length) return { position: pos.clone(), angle: heading };
  }

  let audio;
  function startSound() {
    if (!audio) {
      const ctx = openSound(), out = ctx.createGain();
      out.gain.value = 0;
      out.connect(ctx.destination);
      const buffer = ctx.createBuffer(1, ctx.sampleRate * 3, ctx.sampleRate), data = buffer.getChannelData(0);
      for (let i = 0; i < data.length; i++) data[i] = Math.random() * 2 - 1;
      function sound(source, type, frequency, Q) {
        const filter = ctx.createBiquadFilter(), gain = ctx.createGain();
        filter.type = type;
        filter.frequency.value = frequency;
        filter.Q.value = Q;
        gain.gain.value = 0;
        source.connect(filter).connect(gain).connect(out);
        source.start();
        return { level: gain.gain, pitch: source.frequency };
      }
      const noise = () => Object.assign(ctx.createBufferSource(), { buffer, loop: true });
      const tone = type => Object.assign(ctx.createOscillator(), { type });
      // Each jump of a sawtooth wave makes the filter ring once, which is one click of the freewheel.
      audio = { ctx, out: out.gain, hum: sound(tone('triangle'), 'lowpass', 500, 0), whine: sound(tone('sine'), 'lowpass', 2500, 0),
        clicks: sound(tone('sawtooth'), 'bandpass', 3100, 5), tyres: sound(noise(), 'bandpass', 420, .7), bump: sound(noise(), 'lowpass', 170, 2) };
    }
    resumeSound(audio.ctx);
  }
  function updateSound(coasting, bump) {
    // Until the first key or click, the browser holds the sound back, and all changes would pile up.
    if (audio.ctx.state !== 'running') return;
    const t = audio.ctx.currentTime, fast = Math.abs(speed), turns = fast / (2 * Math.PI * parts.wheelRadius);
    const set = (param, value, soften = .06) => param.setTargetAtTime(value, t, soften);
    set(audio.out, driving.muted || document.hidden ? 0 : .6);
    set(audio.hum.pitch, 70 + 26 * fast);
    set(audio.hum.level, .075 * motor, .12);
    set(audio.whine.pitch, 260 + 105 * fast);
    set(audio.whine.level, .012 * motor, .12);
    // The frequency follows the wheel, so that the clicks slow down with it.
    set(audio.clicks.pitch, 18 * turns, .02);
    set(audio.clicks.level, coasting && turns > .15 ? .16 : 0, .03);
    set(audio.tyres.level, (spec.motor ? .012 : .026) * Math.min(fast, 10));
    if (bump) {
      audio.bump.level.setTargetAtTime(bump * 1.6, t, .003);
      audio.bump.level.setTargetAtTime(0, t + .015, .05);
    }
  }
  function stopSound() {
    audio?.out.setTargetAtTime(0, audio.ctx.currentTime, .025);
  }

  const keys = new Set();
  const held = (...codes) => codes.some(code => keys.has(code));
  function read(pad) {
    const { x } = stick(pad, 0, .08, 1.6), turn = Number(held('KeyA', 'ArrowLeft')) - Number(held('KeyD', 'ArrowRight'));
    return {
      pedal: Math.max(Number(held('KeyW', 'ArrowUp')), squeeze(pad, 7)), brake: Math.max(Number(held('KeyS', 'ArrowDown')), squeeze(pad, 6)),
      turn: turn || -x, stop: held('Space') || press(pad, 5)
    };
  }
  let previous = [];
  function buttons(pad) {
    pad.buttons.forEach((button, i) => {
      if (button.pressed && !previous[i]) command({ 3: 'out', 8: 'camera', 12: 'restart', 14: 'last', 15: 'next', 17: 'camera' }[i]);
    });
    previous = pad.buttons.map(button => button.pressed);
  }
  function command(name) {
    if (name === 'out') getOff();
    else if (name === 'restart') reset();
    else if (name === 'next') step(1);
    else if (name === 'last') step(-1);
    else if (name === 'camera') look.next();
  }
  function step(by) {
    spec = bikes[(bikes.indexOf(spec) + by + bikes.length) % bikes.length];
    parts = models[bikes.indexOf(spec)];
    show();
    ui.flash();
    if (active) pose(0);
    else if (bike.parent) rest();
  }

  // Put the bike and the rider where they are now.
  function pose(dt) {
    const soften = 1 - Math.exp(-16 * dt), dx = Math.sin(yaw), dz = Math.cos(yaw);
    for (const i of [0, 1]) shown[i] += (heights[i] - shown[i]) * soften;
    bike.position.set(pos.x, (shown[0] + shown[1]) / 2, pos.z);
    // While it waits, the bike leans to the left, where the foot is on the ground.
    bike.rotation.set(-Math.atan2(shown[0] - shown[1], parts.wheelbase), yaw, -lean - .13 * waits, 'YXZ');
    parts.steer.rotation.y = wheel;
    parts.crank.rotation.x = crank;
    for (const pedal of parts.pedals) pedal.rotation.x = -crank;
    if (parts.stand) parts.stand.rotation.x = 0;
    person.visible = true;
    bike.updateMatrixWorld(true);
    parts.pedals.forEach((pedal, i) => {
      const { ball } = feet[i], high = i ? -Math.cos(crank) : Math.cos(crank);
      bike.worldToLocal(pedal.getWorldPosition(ball));
      // The heel comes up as the pedal goes down.
      feet[i].tilt = .16 - .14 * high;
    });
    [parts.gripRight, parts.gripLeft].forEach((grip, i) => bike.worldToLocal(parts.steer.localToWorld(palms[i].copy(grip))));
    hips.copy(parts.saddle).y += .1;
    if (waits > .001) {
      // Put the left foot on the ground, or on the kerb beside it.
      const { ball } = feet[1], side = .34, ahead = parts.saddle.z + .22;
      foot.set(pos.x + dz * side + dx * ahead, 0, pos.z - dx * side + dz * ahead);
      foot.y = clamp(world.height(foot.x, foot.z, pos.y, STEP) ?? pos.y, bike.position.y - .1, bike.position.y + .2);
      bike.worldToLocal(foot);
      // Slide off a high saddle, forward and down, as far as the foot needs it.
      const short = Math.max(0, hips.y - foot.y - .94) * waits;
      hips.y -= short;
      hips.z += Math.min(.2, 2.5 * short);
      ball.lerp(foot, waits).y += .1 * Math.sin(Math.PI * waits);
      feet[1].tilt += (.35 - feet[1].tilt) * waits;
    }
    ride(hips, palms, feet, wheel);
  }
  // The bike as it stands with nobody on it.
  function rest() {
    parts.steer.rotation.y = .3;
    if (parts.stand) parts.stand.rotation.x = parts.standDown;
    bike.rotation.z = -spec.slant;
    person.visible = false;
  }

  function follow(dt, pad) {
    controls.target.copy(pos);
    const fast = Math.abs(speed), level = bike.position.y;
    look.behind = press(pad, 11) || held('KeyC');
    look.follow(dt, pad);
    view += Math.atan2(Math.sin(yaw - view), Math.cos(yaw - view)) * (1 - Math.exp(-4 * dt));
    const angle = view + (look.behind ? Math.PI : look.yaw), tilt = look.behind ? 0 : look.pitch;
    camera.fov += (46 + Math.min(10, fast) - camera.fov) * (1 - Math.exp(-3 * dt));
    const wide = (4.3 + fast * .06) * look.zoom;
    distance = dt ? damp(distance, wide, 5, dt) : wide;
    const high = 2.3 * look.zoom, rise = Math.atan2(high, distance) - tilt, far = Math.hypot(high, distance);
    eye.set(pos.x - Math.sin(angle) * Math.cos(rise) * far, level + Math.max(.4, Math.sin(rise) * far), pos.z - Math.cos(angle) * Math.cos(rise) * far);
    before.copy(camera.position);
    if (shake > .01) {
      eye.y += (Math.random() - .5) * shake * .12;
      shake *= Math.exp(-10 * dt);
    }
    const roof = world.ceiling(eye.x, eye.z, pos.y + 1.5);
    if (roof < eye.y + .4) eye.y = roof - .4;
    camera.position.copy(boom(aim.set(pos.x, level + 1.3, pos.z), eye, .3, dt));
    const ground = world.height(camera.position.x, camera.position.z, pos.y, 4);
    if (ground !== undefined) camera.position.y = Math.max(camera.position.y, ground + .4);
    resting = before.distanceToSquared(camera.position);
    camera.lookAt(aim.set(pos.x + Math.sin(angle) * 2, level + 1.05 + Math.max(0, tilt) * far, pos.z + Math.cos(angle) * 2));
    ui.show({ speed: fast }, [['r2', 'W', 'Pedal'], ['l2', 'S', 'Brake'], ['Left stick', 'A D', 'Steer'], ['y', 'F', 'Get off'], ['menu', 'Esc', 'Menu'],
      ['▼', '1 2 3 4', 'Walk · Cycle · Drive · Fly'], ['r1', 'Space', 'Stop'], ['◀ ▶', 'Q E', spec.name], ['view', 'V', 'Camera']]);
    redraw();
  }
  function reset() {
    pos.copy(start.position);
    yaw = view = start.angle;
    speed = hand = wheel = lean = slope = motor = shake = 0;
    crank = READY;
    waits = 1;
    look.reset();
    world.prepare(pos);
    const y = world.height(pos.x, pos.z, pos.y, 3);
    if (y !== undefined) pos.y = y;
    heights.fill(pos.y);
    const found = place(pos.x, pos.z, yaw, 1);
    if (found) [heights[0], heights[1]] = found;
    [shown[0], shown[1]] = heights;
    pose(0);
    follow(0);
  }

  // Go a little way along the bar's curve. Return how hard the bike hit something.
  function advance(far, turn) {
    const way = Math.sign(speed || 1), slip = Math.atan(Math.tan(wheel) / 2), rate = Math.tan(wheel) / parts.wheelbase * Math.cos(slip);
    const x = pos.x, z = pos.z, from = yaw, side = Math.sign(turn) || 1;
    let found, hit = 0;
    // Almost along an edge or stairs, turn away a little. Else stop. A metre on, a slight turn has to lead past it.
    const past = turned => place(x + way * Math.sin(yaw + turned), z + way * Math.cos(yaw + turned), yaw + turned, way);
    for (const aside of [0, .04 * side, -.04 * side]) {
      const next = yaw + rate * far + aside, u = x + Math.sin(next + slip) * far, v = z + Math.cos(next + slip) * far;
      found = (!aside || past(6 * aside)) && place(u, v, next, way);
      if (!found) continue;
      pos.set(u, pos.y, v);
      yaw = next;
      if (aside) speed *= .93;
      break;
    }
    if (!found) return Math.abs(speed);
    let { x: u, z: v, hits, free } = touching(pos.x, pos.z, yaw), along = 0;
    for (const { nx, nz } of hits) {
      const closing = way * (Math.sin(yaw) * nx + Math.cos(yaw) * nz);
      if (closing >= 0) continue;
      hit = Math.max(hit, -closing * Math.abs(speed));
      speed *= 1 - closing * closing;
      // A glancing hit turns the bike along the wall.
      if (closing > -.75) along = way * Math.sign(Math.cos(yaw) * nx - Math.sin(yaw) * nz) * Math.min(.06, -closing * .3);
    }
    const turned = along && touching(u, v, yaw + along);
    if (turned.free) {
      yaw += along;
      ({ x: u, z: v } = turned);
    }
    if (hits.length) {
      const pushed = free && place(u, v, yaw, way);
      if (pushed) found = pushed;
      else if (hit || !touching(x, z, from).hits.length) {
        // Wedged. Go back to the last clear place.
        pos.set(x, pos.y, z);
        yaw = from;
        return Math.max(hit, Math.abs(speed));
      } else [u, v] = [pos.x, pos.z];
    }
    const jolt = Math.max(Math.abs(found[0] - heights[0]), Math.abs(found[1] - heights[1]));
    [heights[0], heights[1]] = found;
    pos.set(u, (found[0] + found[1]) / 2, v);
    if (jolt > .06) {
      shake = 1;
      speed *= .96;
    }
    return hit;
  }
  function tick(now) {
    // After a long pause, the time of a frame can lie before the start of the ride.
    const dt = clamp((now - last) / 1000, 0, .05), pad = gamepad();
    last = now;
    if (ui.paused) {
      if (!quiet) stopSound();
      quiet = true;
      previous = pad?.buttons.map(b => b.pressed) ?? [];
      frame = requestAnimationFrame(tick);
      return;
    }
    if (quiet) startSound();
    quiet = false;
    if (pad) buttons(pad);
    if (!active) return;
    frame = requestAnimationFrame(tick);
    if (!pad && !speed && !keys.size && !world.stale && waits > .999 && Math.abs(hand) < .001 && resting < .00001 && !look.yaw && !look.pitch) return;
    const { pedal, brake, turn, stop } = read(pad);
    const slow = rate => { speed -= Math.sign(speed) * Math.min(Math.abs(speed), rate * dt); };
    const braking = stop || brake > .05 && speed > .05, pushing = pedal > .05 && !braking;
    world.prepare(pos);
    slope = damp(slope, (heights[0] - heights[1]) / parts.wheelbase, 5, dt);
    const effort = pushing ? clamp((spec.limit - speed) / .8, 0, 1) : 0;
    motor = damp(motor, spec.motor ? effort : 0, 8, dt);
    const { x: startX, z: startZ } = pos;
    if (stop) slow(9);
    else if (braking) slow(5.5 * brake);
    else if (pushing && speed < 0) slow(6);
    else if (pushing) {
      const push = pedal * Math.min(spec.start, spec.power * effort / Math.max(speed, .5)), hill = 9.81 * slope;
      // Even the steepest street can be climbed, slowly.
      speed += (push - (speed < 1.2 ? Math.min(hill, .7 * push) : hill)) * dt;
    } else if (brake > .05) speed = Math.max(-1.2 * brake, speed - 1.6 * dt);
    else if (Math.abs(speed) < .25) speed = 0;
    else speed -= 9.81 * slope * dt;
    // Pavements, grass and bare ground drag more than the road.
    const offroad = world.height(pos.x, pos.z, pos.y, .6, true) === undefined;
    if (!braking) slow(.06 + spec.drag * speed * speed + (offroad ? .15 : 0));

    const back = Math.abs(turn) < Math.abs(hand) || turn * hand < 0;
    hand += (turn - hand) * (1 - Math.exp(-(back ? 1.5 : pad ? 1.6 : 1) * spec.hand * dt));
    // The faster, the less the bar turns, so that the lean stays within its limit.
    wheel = hand * Math.min(spec.lock, Math.atan(parts.wheelbase * 9.81 * Math.tan(spec.lean) / (speed * speed + 1e-6)));
    lean = damp(lean, Math.atan(speed * speed * Math.tan(wheel) / parts.wheelbase / 9.81), 9, dt);

    // Short steps, so that a wheel cannot skip a kerb or a wall.
    const steps = Math.ceil(Math.abs(speed) * dt / .12);
    let hit = 0;
    for (let i = 0; i < steps && speed; i++) {
      const strike = advance(speed * dt / steps, turn);
      hit = Math.max(hit, strike);
      if (strike && strike >= Math.abs(speed)) speed = 0;
    }
    // Held up by a wall or an edge, lift the front wheel round with the bar.
    if (!speed && turn && (pushing || brake > .05)) {
      const next = yaw + turn * 1.6 * dt, { x, z, free } = touching(pos.x, pos.z, next), found = free && place(x, z, next, 0);
      if (found) {
        yaw = next;
        [heights[0], heights[1]] = found;
        pos.set(x, (found[0] + found[1]) / 2, z);
      }
    }
    const moved = Math.hypot(pos.x - startX, pos.z - startZ) * Math.sign(speed), roll = moved / parts.wheelRadius;
    parts.front.rotation.x += roll;
    parts.rear.rotation.x += roll;
    // The freewheel lets the feet rest. Backwards, the wheel turns the pedals.
    if (pushing || speed < 0) crank += roll / parts.gear;
    waits = damp(waits, Math.abs(speed) < .3 && !pushing && brake < .05 ? 1 : 0, 9, dt);
    crank += Math.atan2(Math.sin(READY - crank), Math.cos(READY - crank)) * waits * (1 - Math.exp(-7 * dt));
    const bump = Math.max(shake === 1 ? .35 : 0, hit > .5 ? Math.min(1, hit / 6) : 0);
    if (hit > .5) shake = Math.max(shake, Math.min(2, hit / 3));
    if (bump) pad?.vibrationActuator?.playEffect?.('dual-rumble', { duration: 90, strongMagnitude: bump * .5, weakMagnitude: bump }).catch(() => {});
    updateSound(!pushing && speed > 0, bump);
    pose(dt);
    follow(dt, pad);
  }

  function halt() {
    cancelAnimationFrame(frame);
    stopSound();
    keys.clear();
    active = false;
  }
  function stop() {
    if (!active) return;
    halt();
    ui.enter();
    scene.remove(bike);
    controls.enabled = true;
    camera.fov = 40;
    camera.position.copy(pos).add(eye.set(-24, 32, 34));
    controls.update();
    redraw();
  }
  // Get off and leave the bike where it is. Return its place, half its width and length, and where to try to step off: on the
  // left first.
  function leave() {
    halt();
    speed = hand = wheel = lean = motor = 0;
    waits = 1;
    rest();
    world.park(pos.x, pos.z, yaw, ...BODY, pos.y, pos.y + 1.1);
    return { position: pos, yaw, body: BODY, sides: [1, -1, 2, 0] };
  }
  function tidy() {
    world.park();
    scene.remove(bike);
  }
  function run() {
    world.park();
    active = true;
    quiet = false;
    ui.enter('cycle');
    controls.enabled = false;
    scene.add(bike);
    previous = gamepad()?.buttons.map(b => b.pressed) ?? [];
    startSound();
    // Bring the camera over, even if the bike stands still.
    resting = 1;
    last = performance.now();
    frame = requestAnimationFrame(tick);
  }
  // Start at a known place, or on the nearest road. Return false if there is none.
  function begin(spot) {
    const found = spot && fits(spot) || driving.findStart();
    if (!found) return false;
    start = found;
    run();
    reset();
    return true;
  }
  // From afar only simplified ground is loaded, so move closer before starting. With a height and a heading, start right there.
  function begins(x, z, y, heading) {
    controls.target.set(x, y ?? controls.target.y, z);
    if (groundMeshes().some(mesh => world.near(mesh, controls.target))) return begin(heading !== undefined && { x, y, z, heading });
    teleport(x, z, y, heading);
    return true;
  }
  function teleport(x, z, y, heading) {
    stop();
    arrive(x, z, () => begin(heading !== undefined && { x, y: y ?? controls.target.y, z, heading }), y, heading);
  }
  const commands = { KeyF: 'out', KeyR: 'restart', KeyQ: 'last', KeyE: 'next', KeyV: 'camera' };
  const controlKeys = new Set(['KeyW', 'KeyA', 'KeyS', 'KeyD', 'ArrowUp', 'ArrowLeft', 'ArrowDown', 'ArrowRight', 'Space', 'KeyC']);
  addEventListener('keydown', e => {
    if (!active || ui.open || !(e.code in commands || controlKeys.has(e.code))) return;
    e.preventDefault();
    resumeSound(audio?.ctx);
    if (e.code in commands) {
      if (!e.repeat) command(commands[e.code]);
    } else keys.add(e.code);
  });
  addEventListener('keyup', e => keys.delete(e.code));
  addEventListener('blur', () => keys.clear());
  document.addEventListener('visibilitychange', () => { if (document.hidden) stopSound(); });
  renderer.domElement.addEventListener('pointermove', e => {
    if (active && e.buttons) look.add(e.movementX * .004, e.movementY * .004);
  });
  return { get shape() { return active && { object: bike, way: 'cycle', kind: bikes.indexOf(spec), turn: wheel }; },
    get active() { return active; }, get heading() { return active ? yaw : undefined; }, get kind() { return spec.name; },
    look, stop, leave, resume: run, tidy, teleport, start: begins, step, restart: reset, dress };
}
