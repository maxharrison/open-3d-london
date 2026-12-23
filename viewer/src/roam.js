import * as THREE from 'three';
import { gamepad } from './drive.js';
import { createPerson } from './person.js';
import { setupPlane } from './plane.js';

const EYE = 1.7;
const turnTo = angle => Math.atan2(Math.sin(angle), Math.cos(angle));

// Walk as a person seen from behind, fly a plane, or look around with a free camera. All three share
// the ground, walls and roofs that stop the car.
export function setupRoaming({ renderer, scene, camera, controls, world, redraw, arrive, driving, buttons, hud, width, height }) {
  const pos = new THREE.Vector3(), velocity = new THREE.Vector3(), wish = new THREE.Vector3(), ahead = new THREE.Vector3(),
    head = new THREE.Vector3(), seen = new THREE.Matrix4();
  const keys = new Set();
  const canvas = renderer.domElement;
  const { person, animate } = createPerson();
  const canopy = new THREE.Mesh(new THREE.SphereGeometry(2.6, 20, 8, 0, Math.PI * 2, 0, 1.15),
    new THREE.MeshStandardMaterial({ color: 0xd8451c, roughness: .8, side: THREE.DoubleSide, flatShading: true }));
  canopy.position.y = 2.6;
  canopy.castShadow = true;
  const menu = document.querySelector('#aircraft');
  const flight = setupPlane({ world, scene, camera, width, height, menu });
  let parked, nextRumble = 0, padUsed = false;
  menu.onchange = () => {
    menu.blur();
    if (mode === 'fly' || (mode === 'look' && back === 'fly')) flight.command('change');
  };
  menu.addEventListener('keydown', e => e.stopPropagation());
  // mode is walk, fly or look. back is what looking around returns to.
  let mode, back, yaw, pitch, level, grounded, altitude, frame, last, previous = [], facing, quiet, car, message, until = 0;

  const held = (...codes) => codes.some(code => keys.has(code));
  const axis = (more, less) => Number(held(...more)) - Number(held(...less));
  function read(pad) {
    const stick = i => Math.abs(pad?.axes[i] ?? 0) < .12 ? 0 : pad.axes[i];
    const button = i => pad?.buttons[i]?.pressed ?? false;
    return {
      right: axis(['KeyD', 'ArrowRight'], ['KeyA', 'ArrowLeft']) || stick(0),
      forward: axis(['KeyW', 'ArrowUp'], ['KeyS', 'ArrowDown']) || -stick(1),
      up: axis(['Space', 'KeyE'], ['KeyQ']) || Number(button(0)) - Number(button(1)),
      run: held('ShiftLeft', 'ShiftRight') || button(7) || button(10),
      turn: stick(2), tilt: stick(3)
    };
  }
  function look(dx, dy) {
    yaw -= dx;
    pitch = THREE.MathUtils.clamp(pitch - dy, mode === 'look' ? -1.5 : -1.1, mode === 'look' ? 1.5 : .7);
    if (dx || dy) quiet = 0;
  }
  function say(text) {
    message = text;
    until = performance.now() + 4000;
  }
  // Move in short steps, so that a fast one cannot pass through a wall. Slide along what it touches.
  function advance(dt, size, low, high, allowed) {
    const steps = Math.max(1, Math.ceil(velocity.length() * dt / .25));
    for (let i = 0; i < steps; i++) {
      const x = pos.x + velocity.x * dt / steps, z = pos.z + velocity.z * dt / steps;
      for (const [u, v] of [[x, z], [x, pos.z], [pos.x, z]]) {
        const next = world.pushOut(u, v, 0, size, size, pos.y + low, pos.y + high);
        if (!next.free || !allowed(next.x, next.z)) continue;
        pos.x = next.x;
        pos.z = next.z;
        break;
      }
    }
  }
  function walk(dt, input) {
    world.prepare(pos);
    const falling = Boolean(canopy.parent), speed = falling ? 9 : input.run ? 6 : 1.8, before = pos.clone();
    wish.set(input.right * Math.cos(yaw) - input.forward * Math.sin(yaw), 0, -input.right * Math.sin(yaw) - input.forward * Math.cos(yaw));
    wish.clampLength(0, 1).multiplyScalar(speed);
    const grip = 1 - Math.exp(-(grounded ? 12 : 2) * dt);
    velocity.x += (wish.x - velocity.x) * grip;
    velocity.z += (wish.z - velocity.z) * grip;
    advance(dt, .3, .5, EYE, (x, z) => falling ||
      ((!parked || !flight.blocks(x, z)) && world.floor(x, z, pos.y + .5)?.wet === false && !(world.ceiling(x, z, pos.y + .5) < pos.y + EYE)));
    const floor = world.floor(pos.x, pos.z, pos.y + .5), ground = floor?.height;
    if (grounded && input.up > 0) {
      velocity.y = 4.5;
      grounded = false;
    }
    if (!grounded || ground === undefined || pos.y - ground > .6) {
      grounded = false;
      velocity.y = ground === undefined && !falling ? 0 : falling ? THREE.MathUtils.damp(velocity.y, -7, 2, dt) : velocity.y - 12 * dt;
      pos.y += velocity.y * dt;
    }
    if (falling && (pos.y <= (ground ?? 3)) && floor?.wet !== false) {
      // Down in the river or off the map. Start again on the nearest road.
      const { x, z } = pos;
      say('Fished out of the water');
      halt();
      return startWalk(THREE.MathUtils.clamp(x, 0, width), THREE.MathUtils.clamp(z, 0, height));
    }
    if (ground !== undefined && (grounded || (velocity.y <= 0 && pos.y <= ground))) {
      grounded = true;
      velocity.y = 0;
      pos.y = ground;
      canopy.removeFromParent();
    }
    // Soften kerbs and steps, but not jumps.
    level = grounded ? level + (pos.y - level) * (1 - Math.exp(-14 * dt)) : pos.y;
    altitude = 0;
    // Turn to face the way the person moves. Step by what was covered, so that a wall stops the legs too.
    const moved = Math.hypot(pos.x - before.x, pos.z - before.z);
    if (wish.lengthSq()) facing += turnTo(Math.atan2(wish.x, wish.z) - facing) * (1 - Math.exp(-(falling ? 3 : 11) * dt));
    // Bring the camera round behind when nobody is steering it.
    quiet += dt;
    if (quiet > 1.2 && moved && input.forward >= 0) yaw += turnTo(facing + Math.PI - yaw) * (1 - Math.exp(-1.4 * dt));
    const x = Math.sin(facing), z = Math.cos(facing);
    animate(dt, falling ? 0 : moved / dt, falling ? 0 : moved, !grounded, (forward, side) => {
      const under = world.floor(pos.x + x * forward + z * side, pos.z + z * forward - x * side, pos.y + .4)?.height;
      return under === undefined ? 0 : under - level;
    });
    person.position.set(pos.x, level, pos.z);
    person.rotation.y = facing;
    camera.rotation.set(pitch, yaw, 0, 'YXZ');
    // Look over the right shoulder. Come closer where a wall is in the way, and stay above the ground.
    head.set(pos.x, level + 1.55, pos.z);
    camera.position.set(.35, 0, canopy.parent ? 8 : 3.9).applyEuler(camera.rotation).add(head);
    camera.position.copy(world.sweep(head, camera.position, .25));
    const under = world.floor(camera.position.x, camera.position.z, pos.y + 1.5)?.height;
    if (under !== undefined) camera.position.y = Math.max(camera.position.y, under + .3);
    person.visible = camera.position.distanceTo(head) > .7;
    const beside = nearCar();
    hud.textContent = falling ? 'Parachute · WASD steer · Esc exit'
      : 'Walking · WASD move · Shift run · Space jump · F ' + (beside ? 'drive' : nearPlane() ? 'board' : 'fly') + ' · C look around · Esc exit';
  }
  function fly(dt, input, pad) {
    const button = i => pad?.buttons[i]?.value ?? 0;
    const x = pad?.axes[0] ?? 0, y = pad?.axes[1] ?? 0;
    const radius = Math.hypot(x, y);
    const scale = radius > .08 ? Math.min(1, (radius - .08) / .92) ** 1.55 / radius : 0;
    const turn = axis(['KeyA', 'ArrowLeft'], ['KeyD', 'ArrowRight']);
    const climb = axis(['KeyS', 'ArrowDown'], ['KeyW', 'ArrowUp']);
    if (scale || input.turn || input.tilt || button(6) || button(7) || pad?.buttons.some(b => b.pressed)) padUsed = true;
    quiet += dt;
    if (quiet > .8 || input.turn || input.tilt) {
      yaw = THREE.MathUtils.damp(yaw, -input.turn * Math.PI, 9, dt);
      pitch = THREE.MathUtils.damp(pitch, -input.tilt * .88, 9, dt);
    }
    const { crash, impact, warning, rolling } = flight.step(dt, {
      turn: turn || -x * scale, climb: climb || y * scale, keyboard: Boolean(turn || climb),
      rudder: axis(['KeyQ'], ['KeyE']) || button(4) - button(5),
      power: axis(['ShiftLeft', 'ShiftRight'], ['KeyX']) || button(7) - button(6),
      brake: held('Space') ? 1 : button(0), look: yaw, lift: pitch
    });
    if (crash) {
      say('Back in the air');
      flight.launch(flight.pos.x, flight.pos.z, flight.yaw);
      yaw = pitch = 0;
    }
    const now = performance.now();
    if (impact || (now >= nextRumble && (warning || rolling))) {
      const duration = impact ? 190 : 85;
      nextRumble = now + duration * .8;
      pad?.vibrationActuator?.playEffect?.('dual-rumble', { duration, strongMagnitude: impact || rolling * .12,
        weakMagnitude: impact || warning * .65 || rolling * .23 }).catch(() => {});
    }
    pos.copy(flight.pos);
    altitude = Math.max(0, flight.above);
    const out = flight.landed ? 'get out' : 'jump';
    const help = pad && padUsed
      ? 'Left stick pitch / roll · L1 R1 rudder · L2 − / R2 + throttle · Right stick look\n□ flaps · ○ gear · ✕ brake · ▶ plane · ▲ restart · △ ' + out + ' · Create camera · Options exit'
      : 'W S dive / climb · A D roll · Q E rudder · X − / Shift + throttle · Mouse look\nB flaps · G gear · Space brake · V plane · R restart · F ' + out + ' · C camera · Esc exit';
    const text = (now < until ? message + ' · ' : '') + flight.status() + '\n' + help;
    if (hud.textContent !== text) hud.textContent = text;
  }
  function drift(dt, input) {
    // Only index the ground when it is close enough to hit.
    world.prepare(pos, altitude < 60);
    camera.rotation.set(pitch, yaw, 0, 'YXZ');
    // Go faster higher up, where the map moves past more slowly.
    const speed = THREE.MathUtils.clamp(altitude * .7, 8, 120) * (input.run ? 3 : 1);
    camera.getWorldDirection(wish).multiplyScalar(input.forward);
    wish.x += input.right * Math.cos(yaw);
    wish.z -= input.right * Math.sin(yaw);
    wish.y += input.up;
    wish.clampLength(0, 1).multiplyScalar(speed);
    velocity.lerp(wish, 1 - Math.exp(-5 * dt));
    if (velocity.lengthSq() < .0001) velocity.set(0, 0, 0);
    // pos is at the feet. Keep the eye clear of the ground and roofs under it.
    advance(dt, .6, EYE - .6, EYE + .6, () => true);
    const below = world.floor(pos.x, pos.z, pos.y + .5)?.height;
    const roof = world.ceiling(pos.x, pos.z, pos.y + .5) ?? 3000;
    pos.y = Math.min(roof - EYE - .5, Math.max(pos.y + velocity.y * dt, below ?? -5));
    altitude = pos.y - (below ?? 10);
    camera.position.set(pos.x, pos.y + EYE, pos.z);
    hud.textContent = 'Looking around · WASD move · E up · Q down · Shift faster · C go back · Esc exit';
  }
  function tick(now) {
    if (!mode) return;
    frame = requestAnimationFrame(tick);
    const dt = Math.min(.05, (now - last) / 1000);
    last = now;
    const pad = gamepad();
    for (const [i, action] of [[9, stop], [3, change], [8, lookAround]]) {
      if (pad?.buttons[i]?.pressed && !previous[i]) action();
      if (!mode) return;
    }
    if (mode === 'fly') {
      for (const [i, action] of [[1, 'gear'], [2, 'flaps'], [12, 'restart'], [15, 'next']]) {
        if (pad?.buttons[i]?.pressed && !previous[i]) flight.command(action);
      }
    }
    previous = pad?.buttons.map(button => button.pressed) ?? [];
    const input = read(pad);
    if (mode !== 'fly') look(input.turn * 2.6 * dt, input.tilt * 1.8 * dt);
    seen.copy(camera.matrixWorld);
    ({ walk, fly, look: drift })[mode](dt, input, pad);
    if (!mode) return;
    if (mode !== 'fly' && now < until) hud.textContent = message + ' · ' + hud.textContent;
    camera.updateMatrixWorld();
    // The sun, haze and tile order follow the target.
    controls.target.copy(camera.position).addScaledVector(camera.getWorldDirection(ahead), Math.max(10, altitude));
    // Rest while nothing moves.
    if (!seen.equals(camera.matrixWorld)) redraw();
  }
  // Show what the current way of moving needs, and nothing else.
  function dress() {
    const shown = mode === 'look' ? back : mode;
    for (const [object, name] of [[person, 'walk'], [flight.plane, 'fly']]) {
      if (shown === name || (name === 'fly' && parked)) scene.add(object);
      else scene.remove(object);
    }
    hud.classList.toggle('flight', mode === 'fly');
    person.visible = true;
    camera.fov = mode === 'walk' ? 50 : 60;
    for (const [name, title] of [['walk', 'Walk'], ['fly', 'Fly']]) {
      buttons[name].setAttribute('aria-pressed', mode === name);
      buttons[name].textContent = mode === name ? 'Exit ' + name : title;
    }
  }
  function enter(name) {
    const fresh = !mode;
    mode = name;
    quiet = 0;
    dress();
    if (!fresh) return;
    controls.enabled = false;
    hud.hidden = false;
    keys.clear();
    padUsed = Boolean(gamepad());
    previous = gamepad()?.buttons.map(button => button.pressed) ?? [];
    // Without pointer lock, dragging looks around instead.
    if (document.pointerLockElement !== canvas) canvas.requestPointerLock()?.catch?.(() => {});
    last = performance.now();
    frame = requestAnimationFrame(tick);
  }
  function stand(x, y, z, heading) {
    pos.set(x, y, z);
    level = y;
    facing = heading;
    yaw = heading + Math.PI;
    pitch = -.12;
    altitude = 0;
    velocity.set(0, 0, 0);
    grounded = true;
    canopy.removeFromParent();
    enter('walk');
  }
  // Walk from the road nearest to a point. Move there first, so that its detailed tiles load.
  function startWalk(x, z) {
    arrive(x, z, () => {
      const start = driving.findStart();
      if (start) stand(start.position.x, start.position.y, start.position.z, start.angle);
    });
  }
  function launch(x, z, heading) {
    parked = false;
    flight.launch(x, z, heading);
    pos.copy(flight.pos);
    yaw = pitch = 0;
    altitude = flight.above;
    enter('fly');
  }
  function nearPlane() {
    return parked && pos.distanceTo(flight.pos) < 4;
  }
  // Stand within a step or two of the car's side, whatever its size.
  function nearCar() {
    if (!car) return false;
    const x = pos.x - car.position.x, z = pos.z - car.position.z, sin = Math.sin(car.yaw), cos = Math.cos(car.yaw);
    return Math.abs(x * cos - z * sin) < car.body[0] + 2 && Math.abs(x * sin + z * cos) < car.body[1] + 2 &&
      Math.abs(pos.y - car.position.y) < 2;
  }
  // F gets out of the car, back in beside it, into the plane anywhere else, and out of the plane.
  function change() {
    if (mode === 'look') lookAround();
    else if (mode === 'fly') {
      const { yaw: heading, spec } = flight;
      if (flight.landed) {
        if (flight.speed) return say('Stop to get out');
        // Step ahead of a low wing, or under the trainer's high one.
        const forward = spec.fixed ? .1 : spec.wing[0][2] + .7;
        for (const side of [-1, 1]) {
          const x = pos.x + Math.cos(heading) * side * (spec.width + .85) + Math.sin(heading) * forward;
          const z = pos.z - Math.sin(heading) * side * (spec.width + .85) + Math.cos(heading) * forward;
          const floor = world.floor(x, z, pos.y);
          if (!floor || floor.wet || world.pushOut(x, z, 0, .3, .3, floor.height + .4, floor.height + EYE).hits.length) continue;
          parked = true;
          return stand(x, floor.height, z, heading);
        }
        return say('No room to get out');
      }
      stand(flight.pos.x, flight.pos.y, flight.pos.z, heading);
      grounded = false;
      velocity.set(Math.sin(heading) * 12, -2, Math.cos(heading) * 12);
      person.add(canopy);
    } else if (nearPlane()) {
      parked = false;
      flight.board();
      yaw = pitch = 0;
      enter('fly');
    } else if (nearCar()) {
      halt();
      car = null;
      driving.resume();
    } else if (!canopy.parent) launch(pos.x, pos.z, facing);
  }
  function getOut() {
    car = driving.leave();
    const { position, yaw: heading, body } = car;
    world.prepare(position);
    // Step out on the right, the driver's side, or wherever there is room.
    for (const angle of [-1, 1, 2, 0]) {
      const a = heading + angle * Math.PI / 2, far = body[angle % 2 ? 0 : 1] + .65;
      const x = position.x + Math.sin(a) * far, z = position.z + Math.cos(a) * far;
      const floor = world.floor(x, z, position.y + .6);
      if (floor?.wet === false && !world.pushOut(x, z, 0, .3, .3, position.y + .5, position.y + EYE).hits.length) {
        return stand(x, floor.height, z, heading);
      }
    }
    say('No room to get out');
    car = null;
    driving.resume();
  }
  function lookAround() {
    if (mode === 'look') {
      if (back === 'walk') yaw = facing + Math.PI;
      else yaw = pitch = 0;
      pos.copy(back === 'walk' ? person.position : flight.pos);
      velocity.set(0, 0, 0);
      pitch = back === 'walk' ? -.12 : 0;
      enter(back);
    } else if (!canopy.parent) {
      back = mode;
      camera.getWorldDirection(ahead);
      yaw = Math.atan2(-ahead.x, -ahead.z);
      pitch = Math.asin(ahead.y);
      pos.copy(camera.position).y -= EYE;
      velocity.set(0, 0, 0);
      enter('look');
    }
  }
  function halt() {
    cancelAnimationFrame(frame);
    mode = undefined;
    parked = false;
    canopy.removeFromParent();
    dress();
    document.exitPointerLock();
    hud.hidden = true;
  }
  function stop() {
    car = null;
    driving.tidy();
    if (!mode) return;
    halt();
    controls.enabled = true;
    camera.fov = 40;
    // Turn back to the orbit view around what is ahead.
    camera.getWorldDirection(ahead);
    const drop = Math.max(20, altitude);
    controls.target.set(pos.x + ahead.x * drop, pos.y - altitude, pos.z + ahead.z * drop);
    camera.position.set(pos.x - ahead.x * 20, pos.y + 30, pos.z - ahead.z * 20);
    camera.up.set(0, 1, 0);
    controls.update();
    redraw();
  }
  buttons.walk.addEventListener('click', () => {
    buttons.walk.blur();
    if (driving.active) getOut();
    else if (mode === 'walk') stop();
    else if (mode === 'fly') change();
    else {
      const { x, z } = mode ? pos : controls.target;
      stop();
      startWalk(x, z);
    }
  });
  buttons.fly.addEventListener('click', () => {
    buttons.fly.blur();
    if (mode === 'fly') return stop();
    if (mode === 'walk') return launch(pos.x, pos.z, facing);
    const heading = Math.atan2(controls.target.x - camera.position.x, controls.target.z - camera.position.z), { x, z } = controls.target;
    driving.stop();
    stop();
    launch(x, z, heading);
  });
  addEventListener('keydown', e => {
    // The car has already dealt with a key that it used.
    if (!mode || e.defaultPrevented) return;
    padUsed = false;
    const action = { KeyR: 'restart', KeyV: 'next', KeyG: 'gear', KeyB: 'flaps' }[e.code];
    if (mode === 'fly' && action) {
      if (!e.repeat) flight.command(action);
    } else if (e.code === 'Escape') stop();
    else if (e.code === 'KeyF' || e.code === 'KeyC') {
      if (!e.repeat) (e.code === 'KeyF' ? change : lookAround)();
    } else keys.add(e.code);
    if (e.code === 'Space' || e.code.startsWith('Arrow')) e.preventDefault();
  });
  addEventListener('keyup', e => keys.delete(e.code));
  addEventListener('blur', () => keys.clear());
  canvas.addEventListener('pointermove', e => {
    if (!mode) return;
    if (document.pointerLockElement === canvas) look(e.movementX * .0022, e.movementY * .0022);
    else if (e.buttons) look(e.movementX * -.004, e.movementY * -.004);
  });
  canvas.addEventListener('click', () => {
    if (mode && document.pointerLockElement !== canvas) canvas.requestPointerLock()?.catch?.(() => {});
  });
  // The browser takes the first Escape to release the pointer, so leave then too.
  document.addEventListener('pointerlockchange', () => {
    if (mode && document.pointerLockElement !== canvas) stop();
  });
  return { get active() { return Boolean(mode); }, get walking() { return mode === 'walk' && !canopy.parent; },
    get heading() { return mode === 'fly' ? flight.yaw : mode === 'walk' ? facing : mode ? yaw + Math.PI : undefined; }, stop, getOut };
}
