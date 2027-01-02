import * as THREE from 'three';
import { aircraft } from './aircraft.js';
import { setupHelicopter } from './helicopter.js';
import { detail } from './detail.js';
import { createDriver } from './driver.js';
import { gamepad, press, setupBoom, setupLook, setupSlide, squeeze, stick, WAIT } from './pad.js';
import { BEND, LOW, createPerson } from './person.js';
import { setupPlane } from './plane.js';
import { setupTouch } from './touch.js';
import { setupWalkSound } from './walk-sound.js';

const EYE = 1.7;
const turnTo = angle => Math.atan2(Math.sin(angle), Math.cos(angle));

// Walk as a person seen from behind, fly a plane or a helicopter, or look around with a free camera. All three share
// the ground, walls and roofs that stop the car.
export function setupRoaming({ renderer, scene, camera, controls, world, redraw, arrive, driving, cycling, ui, area, highest, shaded, depth, trains }) {
  const pos = new THREE.Vector3(), velocity = new THREE.Vector3(), wish = new THREE.Vector3(), ahead = new THREE.Vector3(),
    head = new THREE.Vector3(), seen = new THREE.Matrix4();
  const keys = new Set();
  const canvas = renderer.domElement, stroll = setupLook(-1.1, .7), boom = setupBoom(world), slide = setupSlide();
  const { person, animate, deep, dress: dressPerson } = createPerson();
  const canopy = new THREE.Mesh(new THREE.SphereGeometry(2.6, 20, 8, 0, Math.PI * 2, 0, 1.15),
    new THREE.MeshStandardMaterial({ color: 0xd8451c, roughness: .8, side: THREE.DoubleSide, flatShading: true }));
  canopy.position.y = 2.6;
  canopy.castShadow = true;
  const muted = () => driving.muted;
  const sound = setupWalkSound(() => muted() || ui.paused);
  const planes = setupPlane({ world, scene, camera, area, highest, muted });
  const copter = setupHelicopter({ world, camera, area, highest, shaded, muted });
  // parked is the plane or the helicopter that stands and waits.
  const pilot = createDriver();
  let flight = planes, parked, nextRumble = 0, lifted = false;
  // mode is walk, fly or look. back is what looking around returns to.
  let mode, back, yaw, pitch, level, grounded, altitude, frame, last, previous = [], facing, quiet, car, aboard, seated, arm, within, turnedRound, crouched = false, bend = 0;

  const thumb = setupTouch(canvas, {
    crouch: () => crouch(),
    act: () => change(),
    active: () => ui.touch && !ui.open && mode === 'walk',
    look(turn, tilt) {
      quiet = 0;
      look(turn, tilt);
    }
  });
  const held = (...codes) => codes.some(code => keys.has(code));
  const axis = (more, less) => Number(held(...more)) - Number(held(...less));
  function read(pad) {
    const move = stick(pad, 0, .12, 1);
    return {
      right: axis(['KeyD', 'ArrowRight'], ['KeyA', 'ArrowLeft']) || move.x || thumb.x,
      forward: axis(['KeyW', 'ArrowUp'], ['KeyS', 'ArrowDown']) || -move.y || -thumb.y,
      up: axis(['Space', 'KeyE'], ['KeyQ']) || Number(press(pad, 0)) - Number(press(pad, 1)),
      jump: held('Space') || press(pad, 2) || thumb.jump,
      run: held('ShiftLeft', 'ShiftRight') || press(pad, mode === 'walk' ? 0 : 7) || press(pad, 10) || thumb.run,
      behind: held('KeyC') || press(pad, 11)
    };
  }
  function look(turn, tilt) {
    if (mode === 'fly') return flight.look.add(turn, tilt);
    yaw += turn;
    pitch = THREE.MathUtils.clamp(pitch + tilt, mode === 'look' ? -1.5 : -1.1, mode === 'look' ? 1.5 : .7);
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
  // How high the nearest platform beside the person is, if it is too high to step on and low enough to climb. A handrail or a
  // balustrade is too narrow to stand on.
  function ledge() {
    for (let i = 0; i < 8; i++) {
      const [near, far] = [.9, 1.7].map(r => {
        const x = pos.x + r * Math.sin(i * Math.PI / 4), z = pos.z + r * Math.cos(i * Math.PI / 4), top = world.floor(x, z, pos.y + 1.6)?.height;
        return world.ceiling(x, z, top + .5) < top + EYE ? undefined : top;
      });
      if (near > pos.y + .6 && Math.abs(far - near) < .1) return near - pos.y;
    }
  }
  function walk(dt, input, pad) {
    if (aboard !== undefined) return walkAboard(dt, input);
    world.prepare(pos);
    if (grounded && trains.board(pos)) {
      aboard = trains.car.yaw;
      arm = 1;
      velocity.applyAxisAngle(camera.up, -aboard);
      return walkAboard(dt, input);
    }
    const refuge = grounded && trains.escape(pos);
    if (refuge) {
      ui.say('Mind the train');
      return stand(refuge.x, refuge.y, refuge.z, facing);
    }
    const falling = Boolean(canopy.parent), before = pos.clone();
    if (falling || input.jump) crouched = false;
    const speed = falling ? 9 : crouched ? input.run ? 1.6 : .8 : input.run ? 6 : 1.8;
    wish.set(input.right * Math.cos(yaw) - input.forward * Math.sin(yaw), 0, -input.right * Math.sin(yaw) - input.forward * Math.cos(yaw));
    wish.clampLength(0, 1).multiplyScalar(speed);
    const grip = 1 - Math.exp(-(grounded ? 12 : 2) * dt);
    velocity.x += (wish.x - velocity.x) * grip;
    velocity.z += (wish.z - velocity.z) * grip;
    const dry = floor => floor?.wet === false && !floor.buried;
    advance(dt, .3, .5, EYE, (x, z) => falling ||
      ((!parked || !parked.blocks(x, z)) && dry(world.footing(x, z, pos.y)) && !(world.ceiling(x, z, pos.y + .5) < pos.y + EYE)));
    const floor = world.footing(pos.x, pos.z, pos.y), ground = floor?.height;
    // From the track, a jump next to a platform is high enough to get back up.
    const below = depth(pos), edge = below > 3 && grounded && trains.onTrack(pos) && ledge();
    deep.value = THREE.MathUtils.smoothstep(below, .1, 1.5);
    if (grounded && input.jump) {
      velocity.y = edge ? Math.sqrt(24 * (edge + .3)) : 4.5;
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
      ui.say('Fished out of the water');
      halt();
      return startWalk(THREE.MathUtils.clamp(x, area.west, area.east), THREE.MathUtils.clamp(z, area.north, area.south));
    }
    let landing = 0;
    if (ground !== undefined && (grounded || (velocity.y <= 0 && pos.y <= ground))) {
      if (!grounded) landing = -velocity.y;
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
    // Slide the camera round behind a person who walks, when nobody is steering it.
    quiet = stroll.idle ? quiet + dt : 0;
    const behind = facing + Math.PI;
    yaw = behind + slide(turnTo(yaw - behind), dt, quiet > WAIT && moved && input.forward >= 0);
    const x = Math.sin(facing), z = Math.cos(facing);
    // Two frames can come at the same time.
    const pace = moved / (dt || 1);
    const step = animate(dt, falling ? 0 : pace, falling ? 0 : moved, !grounded, (forward, side) => {
      const under = world.floor(pos.x + x * forward + z * side, pos.z + z * forward - x * side, pos.y + .4)?.height;
      return under === undefined ? 0 : under - level;
    }, crouched ? 'crouch' : undefined);
    bend = THREE.MathUtils.damp(bend, Number(crouched), BEND, dt);
    if (canopy.parent) sound.wind(velocity.length());
    else {
      if (falling) sound.stopWind();
      if (step || landing > 1) sound.step(floor?.sound ?? 0, pace, landing);
    }
    person.position.set(pos.x, level, pos.z);
    person.rotation.y = facing;
    // A phone held upright is narrow, so look higher and lower instead.
    camera.fov = Math.max(50, 2 * THREE.MathUtils.radToDeg(Math.atan(.34 / camera.aspect)));
    camera.rotation.set(input.behind ? -.12 : pitch, input.behind ? yaw + Math.PI : yaw, 0, 'YXZ');
    // Look over the right shoulder. Come closer where a wall is in the way, and stay above the ground.
    head.set(pos.x, level + 1.55 - LOW * bend, pos.z);
    camera.position.set(.35, 0, (canopy.parent ? 8 : 3.9) * stroll.zoom).applyEuler(camera.rotation).add(head);
    boom(head, camera.position, .25, dt);
    const under = world.floor(camera.position.x, camera.position.z, pos.y + 1.5)?.height;
    if (under !== undefined) camera.position.y = Math.max(camera.position.y, under + .3);
    person.visible = camera.position.distanceTo(head) > .7;
    const near = nearCar() || Boolean(nearPlane());
    ui.show({ low: crouched, hint: falling ? 'Parachute' : edge ? 'Jump to climb up' : trains.sign(pos) }, [
      ['Left stick', 'W A S D', falling ? 'Steer' : 'Walk'], ['Right stick', 'Mouse', 'Look'],
      ...near && !falling ? [['y', 'F', car?.ride === cycling ? 'Get on' : 'Get in', true]] : [], ['menu', 'Esc', 'Menu'], ['▼', '1 2 3 4', 'Walk · Cycle · Drive · Fly'],
      ...falling ? [] : [['b', 'X', crouched ? 'Stand up' : 'Crouch'], ['a', 'Shift', 'Run'], ['x', 'Space', 'Jump']], ['view', 'V', 'Camera']]);
  }
  // Walk about in a train. All of it happens in the frame of the car, which carries the person along: place and speed are those in
  // the car, and the view turns with it.
  function walkAboard(dt, input) {
    const { yaw: heading, speed, sign, at, out, x, z, car: body, turned: back } = trains.car;
    if (out) {
      ui.say('This train ends here');
      return stand(out.x, out.y, out.z, facing);
    }
    // In another body of the train, or after it has turned round, the frame is a new one and the person has not turned.
    if (body !== within || back !== turnedRound) {
      if (within !== undefined) {
        aboard = heading;
        velocity.x = velocity.z = 0;
        if (seated && back !== turnedRound) seated = { ...seated, x: -seated.x, z: -seated.z };
      }
      [within, turnedRound] = [body, back];
    }
    const turned = turnTo(heading - aboard);
    aboard = heading;
    yaw += turned;
    facing += turned;
    deep.value = 1;
    if (seated && Math.hypot(input.right, input.forward) > .3 || input.jump) seated = undefined;
    if (seated || input.jump) crouched = false;
    // Which way to go, seen from the car.
    const way = yaw - heading, sin = Math.sin(way), cos = Math.cos(way), pace = crouched ? input.run ? 1.2 : .8 : input.run ? 3.4 : 1.6;
    wish.set(input.right * cos - input.forward * sin, 0, -input.right * sin - input.forward * cos).clampLength(0, 1).multiplyScalar(seated ? 0 : pace);
    velocity.lerp(new THREE.Vector3(wish.x, velocity.y, wish.z), 1 - Math.exp(-(grounded ? 12 : 2) * dt));
    if (grounded && input.jump) {
      velocity.y = 2.2;
      grounded = false;
    }
    let y = trains.car.y + velocity.y * dt;
    if (!grounded) velocity.y -= 12 * dt;
    const landing = y <= 0 && !grounded ? Math.max(0, -velocity.y) : 0;
    if (y <= 0) {
      y = velocity.y = 0;
      grounded = true;
    }
    const left = trains.walk(velocity.x * dt, velocity.z * dt, y), now = trains.car, moved = Math.hypot(now.x - x, now.z - z);
    pos.copy(at(now));
    level = pos.y;
    altitude = 0;
    if (wish.lengthSq()) facing += turnTo(Math.atan2(wish.x, wish.z) + heading - facing) * (1 - Math.exp(-11 * dt));
    quiet = stroll.idle ? quiet + dt : 0;
    const behind = facing + Math.PI;
    yaw = behind + slide(turnTo(yaw - behind), dt, quiet > WAIT && moved && input.forward >= 0);
    const walking = moved / (dt || 1), step = animate(dt, walking, moved, !grounded, () => 0, seated ? 'sit' : crouched ? 'crouch' : undefined);
    bend = THREE.MathUtils.damp(bend, Number(crouched), BEND, dt);
    if (!seated && (step || landing > 1)) sound.step(4, walking, landing);
    person.position.copy(pos);
    person.rotation.y = facing;
    person.scale.y = 1 - .11 * trains.low;
    camera.fov = Math.max(60, 2 * THREE.MathUtils.radToDeg(Math.atan(.34 / camera.aspect)));
    camera.rotation.set(input.behind ? -.12 : pitch, input.behind ? yaw + Math.PI : yaw, 0, 'YXZ');
    // Near, a little farther, or through the eyes of the person, as of whoever sits or crouches to look out. Come closer where the car has
    // no room.
    const eyes = seated ?? { x: now.x, y: now.y + 1.55 - LOW * bend, z: now.z }, far = seated ? 0 : [1.9, 3.1, 0][stroll.reach] * (1 - THREE.MathUtils.smoothstep(bend, 0, .9));
    ahead.set(far ? .22 : 0, far ? .08 : 0, far).applyEuler(camera.rotation).applyAxisAngle(camera.up, -heading);
    const free = trains.room(eyes, { x: eyes.x + ahead.x, y: eyes.y + ahead.y, z: eyes.z + ahead.z });
    arm = Math.min(free, THREE.MathUtils.damp(arm, 1, 3, dt));
    camera.position.copy(at({ x: eyes.x + ahead.x * arm, y: eyes.y + ahead.y * arm, z: eyes.z + ahead.z * arm }));
    person.visible = far * arm > .75;
    const seat = seated ? undefined : trains.seat();
    ui.show({ speed, hint: sign, act: seated ? 'Stand up' : seat && 'Sit down', low: crouched }, [['Left stick', 'W A S D', seated ? 'Get up' : 'Walk'], ['Right stick', 'Mouse', 'Look'],
      ['b', 'X', crouched ? 'Stand up' : 'Crouch'], ['menu', 'Esc', 'Menu'], ['▼', '1 2 3 4', 'Walk · Cycle · Drive · Fly'], ['a', 'Shift', 'Run'], ['x', 'Space', 'Jump'], ['view', 'V', 'Camera']]);
    if (!left) return;
    // Out on the platform. From here on the ground counts again.
    leaveTrain();
    velocity.applyAxisAngle(camera.up, heading);
    world.prepare(pos);
  }
  function leaveTrain() {
    aboard = seated = within = undefined;
    person.scale.y = 1;
    trains.leave();
  }
  function fly(dt, input, pad) {
    const helicopter = flight === copter, onGround = flight.landed;
    const { x, y } = stick(pad, 0, .1, 1.3);
    const turn = axis(['ArrowLeft', 'Numpad4'], ['ArrowRight', 'Numpad6']);
    const climb = helicopter ? axis(['KeyS', 'ArrowDown', 'Numpad5', 'Numpad2'], ['KeyW', 'ArrowUp', 'Numpad8'])
      : axis(['ArrowDown', 'Numpad5', 'Numpad2'], ['ArrowUp', 'Numpad8']);
    const power = helicopter ? axis(['Space'], ['ShiftLeft', 'ShiftRight']) : axis(['KeyW'], ['KeyS']);
    flight.look.behind = input.behind;
    const { crash, impact, warning, rolling } = flight.step(dt, {
      turn: turn || -x, climb: climb || y, keyboard: Boolean(turn || climb), precision: Boolean(turn),
      rudder: axis(['KeyA'], ['KeyD']) || squeeze(pad, 4) - squeeze(pad, 5),
      power: power || squeeze(pad, 7) - squeeze(pad, 6)
    }, pad);
    if (crash) {
      ui.say('Back in the air');
      flight.crash();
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
    flight.model.simple(detail.simple);
    flight.model.cabin.add(pilot.person);
    if (!detail.simple) pilot.steer(flight.model.seat, 0);
    const stopped = flight.landed && !flight.speed, figures = flight.figures();
    if (helicopter && !lifted) {
      if (onGround && !flight.landed) {
        lifted = true;
        ui.say('Release the controls to slow down and hover', 4500);
      } else if (flight.landed) figures.hint = `Hold ${ui.names?.r2 ?? 'Space'} to lift off`;
    }
    ui.show(figures, helicopter ? [['Left stick', 'W S', 'Forward, back'], ['l1 r1', 'A D', 'Turn'], ['r2 l2', 'Space Shift', 'Up, down'],
      ['Left stick', '← →', 'Sideways'], ['b', 'L', 'Landing view'], ['y', 'F', stopped ? 'Get out' : 'Jump', stopped],
      ['Right stick', 'Mouse', 'Look'], ['menu', 'Esc', 'Menu'], ['▼', '1 2 3 4', 'Walk · Cycle · Drive · Fly'],
      ['◀ ▶', 'Q E', flight.spec.name], ['view', 'V', 'Camera']] : [['Left stick', '↑ ↓', 'Dive, climb'], ['Left stick', '← →', 'Roll'], ['r2 l2', 'W S', 'Speed'],
      ['y', 'F', flight.landed ? 'Get out' : 'Jump', stopped], ['menu', 'Esc', 'Menu'], ['▼', '1 2 3 4', 'Walk · Cycle · Drive · Fly'],
      ['l1 r1', 'A D', 'Rudder'], ['◀ ▶', 'Q E', flight.spec.name], ['l3', 'G', 'Wheels'], ['b', 'B', 'Flaps'], ['view', 'V', 'Camera']]);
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
    ui.show({ hint: 'Free camera' }, [['Left stick', 'W A S D', 'Move'], ['Right stick', 'Mouse', 'Look'], ['a b', 'E Q', 'Up, down'], ['r2', 'Shift', 'Faster'], ['y', 'T', 'Back'], ['menu', 'Esc', 'Menu']]);
  }
  function tick(now) {
    if (!mode) return;
    // After a long pause, the time of a frame can lie before the start.
    const dt = Math.min(.05, Math.max(0, now - last) / 1000);
    last = now;
    const pad = gamepad();
    // The trains of a room go on in the menu, and carry the person along.
    const paused = ui.paused, carried = mode === 'walk' && aboard !== undefined && trains.sharing;
    if (paused || muted()) sound.hush();
    if (paused && !carried) {
      frame = requestAnimationFrame(tick);
      thumb.drop();
      flight.hush();
      if (parked) parked.hush();
      trains.hush();
      previous = pad?.buttons.map(button => button.pressed) ?? [];
      return;
    }
    if (!paused) for (const [i, action] of [[3, change], [1, crouch], [8, zoom], [17, zoom]]) {
      if (press(pad, i) && !previous[i]) action();
      if (!mode) return;
    }
    if (mode === 'fly') {
      for (const [i, action] of [[10, 'gear'], [1, flight === copter ? 'landing' : 'flaps'], [12, 'restart'], [14, 'last'], [15, 'next']]) {
        if (press(pad, i) && !previous[i]) command(action);
      }
    }
    previous = pad?.buttons.map(button => button.pressed) ?? [];
    const input = paused ? { right: 0, forward: 0 } : read(pad);
    if (mode !== 'fly' && !paused) look(...stroll.step(dt, pad));
    seen.copy(camera.matrixWorld);
    const moved = mode === 'walk' && trains.step(dt, pos, paused);
    ({ walk, fly, look: drift })[mode](dt, input, pad);
    if (!mode) return;
    camera.updateMatrixWorld();
    // The sun, haze and tile order follow the target.
    controls.target.copy(camera.position).addScaledVector(camera.getWorldDirection(ahead), Math.max(10, altitude));
    // Rest while nothing moves. The rotor of a parked helicopter runs down.
    if (moved || parked?.rest?.(dt) || (mode === 'fly' && flight.moving) || !seen.equals(camera.matrixWorld)) redraw();
    // Queue the next step after the draw. Otherwise it can find the previous draw still pending and skip every other frame.
    frame = requestAnimationFrame(tick);
  }
  // Show what the current way of moving needs, and nothing else.
  function dress() {
    const shown = mode === 'look' ? back : mode;
    for (const [there, ...objects] of [[shown === 'walk', person], ...[planes, copter].map(craft => [parked === craft || (shown === 'fly' && flight === craft), craft.plane, craft.mark])]) {
      for (const object of objects) {
        if (there) scene.add(object);
        else scene.remove(object);
      }
    }
    if (mode !== 'fly' || flight !== planes) planes.hush();
    if (mode !== 'fly' || flight !== copter) copter.hush();
    if (shown !== 'walk') crouched = false;
    if (mode !== 'walk') trains.hush();
    if (mode !== 'walk') sound.hush();
    person.visible = true;
    pilot.person.visible = shown === 'fly';
    camera.fov = 60;
  }
  function zoom() {
    (mode === 'fly' ? flight.look : stroll).next();
  }
  function enter(name) {
    const fresh = !mode;
    mode = name;
    if (mode === 'fly') leaveTrain();
    quiet = 0;
    dress();
    ui.enter(mode === 'look' ? back : mode);
    if (!fresh) return;
    ui.help();
    controls.enabled = false;
    keys.clear();
    previous = gamepad()?.buttons.map(button => button.pressed) ?? [];
    grab();
    last = performance.now();
    frame = requestAnimationFrame(tick);
  }
  // Without pointer lock, dragging looks around instead. Phones have none.
  function grab() {
    if (!ui.touch && document.pointerLockElement !== canvas) canvas.requestPointerLock()?.catch?.(() => {});
  }
  // The planes and the helicopter are one list.
  function choose(by) {
    const index = flight === copter ? aircraft.length : planes.index;
    const all = aircraft.length + 1, next = (index + by + all) % all;
    flight = next < aircraft.length ? planes : copter;
    if (flight === planes) planes.pick(next);
  }
  function command(name) {
    if (name === 'next' || name === 'last') {
      const before = flight, { pos: { x, y, z }, yaw: heading } = before;
      choose(name === 'next' ? 1 : -1);
      if (flight === copter) copter.take(x, y, z, heading);
      else planes.launch(x, z, heading);
      dress();
    }
    if (name === 'restart') flight.restart();
    const text = flight.command?.(name);
    if (text) ui.say(text);
    else ui.flash();
  }
  function stand(x, y, z, heading, inside) {
    if (!inside) leaveTrain();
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
  // Look outwards from a point for ground with room for a person: dry, clear of walls, and not inside a building or under a
  // floor.
  function findGround({ x, y, z }) {
    for (let r = 0; r < 150; r++) for (let i = 0, count = Math.max(1, 3 * r); i < count; i++) {
      const a = 2 * Math.PI * i / count, u = x + r * Math.sin(a), v = z + r * Math.cos(a), floor = world.floor(u, v, y + 1), low = floor?.height;
      if (floor?.wet !== false || world.ceiling(u, v, low + .5) < low + EYE || world.pushOut(u, v, 0, .3, .3, low + .5, low + EYE).hits.length) continue;
      // From the river the pavement can be above the search limit, leaving only a platform far below it.
      if (low < y - 3 && world.height(u, v, y, Infinity) > low + .5) continue;
      if (world.floor(u, v, low + 3).height > low + .5) continue;
      if (world.lowest({ x: u, y: low + .5, z: v }) < low + 3) return { x: u, y: low, z: v };
    }
  }
  // Walk from the road nearest to a point, or else from the nearest ground, which can be a floor above it. Move there first,
  // so that its detailed tiles load.
  function startWalk(x, z, along, deck) {
    const heading = along ?? Math.atan2(x - camera.position.x, z - camera.position.z);
    arrive(x, z, () => {
      // On a bridge, look from above it, or the ground below would be as good.
      if (deck) controls.target.y = 25;
      const start = driving.findStart(true, along !== undefined), { x: u, y, z: v } = controls.target;
      const spot = start?.position ?? findGround(controls.target) ?? findGround({ x: u, y: y + 10, z: v });
      if (spot) stand(spot.x, spot.y, spot.z, start?.angle ?? heading);
      else ui.say('No ground nearby');
    }, undefined, along);
  }
  // Start at a place that is known to be good.
  function startAt(name, { x, y, z, heading, tilt }) {
    if (mode) stop();
    if (name === 'fly') launch(x, z, heading, y);
    else arrive(x, z, () => {
      world.prepare(new THREE.Vector3(x, y, z));
      const floor = world.floor(x, z, y + 3);
      if (floor?.wet === false) {
        stand(x, floor.height, z, heading);
        if (tilt) pitch = tilt;
      } else startWalk(x, z);
    }, y, heading);
  }
  // Get into a train beside somebody. who says where they are by the time that the place has loaded.
  async function join(who, otherwise) {
    if (mode) stop();
    await trains.load();
    const first = who(), point = first && trains.spot(first)?.point;
    if (!point) return otherwise();
    arrive(point.x, point.z, () => {
      const spot = who();
      if (!spot || !trains.enter(spot, trains.spot(spot)?.point ?? point)) return otherwise();
      const { yaw: heading, at, x, y, z } = trains.car, there = at({ x, y, z });
      stand(there.x, there.y, there.z, heading, true);
      aboard = heading;
      arm = 1;
    }, point.y);
  }
  function launch(x, z, heading, y) {
    parked = false;
    const begin = low => {
      flight.launch(x, z, heading, low);
      pos.copy(flight.pos);
      altitude = flight.above;
      enter('fly');
    };
    // A plane starts in the air. The helicopter needs the ground there first.
    if (flight === planes || mode) begin(pos.y);
    else arrive(x, z, () => begin(world.height(x, z, controls.target.y, 1e3) ?? controls.target.y), y, heading);
  }
  function nearPlane() {
    return parked && pos.distanceTo(parked.pos) < 4;
  }
  // Stand within a step or two of the side of the car or the bike, whatever its size.
  function nearCar() {
    if (!car) return false;
    const x = pos.x - car.position.x, z = pos.z - car.position.z, sin = Math.sin(car.yaw), cos = Math.cos(car.yaw);
    return Math.abs(x * cos - z * sin) < car.body[0] + 2 && Math.abs(x * sin + z * cos) < car.body[1] + 2 &&
      Math.abs(pos.y - car.position.y) < 2;
  }
  // Whoever sits gets up first.
  function crouch() {
    if (mode !== 'walk' || canopy.parent) return;
    crouched = !crouched;
    seated = undefined;
  }
  // F interacts with the current ride or one next to the walker.
  function change() {
    if (mode === 'look') lookAround();
    else if (aboard !== undefined) {
      const seat = seated ? undefined : trains.seat();
      if (seat) {
        // Look across the aisle, or ahead from the seats at the windscreen.
        velocity.set(0, 0, 0);
        facing = aboard + seat.facing;
        yaw = facing + Math.PI;
        pitch = -.05;
      }
      seated = seat;
    } else if (mode === 'fly') {
      const { yaw: heading, spec } = flight;
      if (flight.landed) {
        if (flight.speed) return ui.say('Stop to get out');
        // Step ahead of a low wing, or under the trainer's high one.
        const forward = spec.fixed ? .1 : spec.wing[0][2] + .7;
        for (const side of [-1, 1]) {
          const x = pos.x + Math.cos(heading) * side * (spec.width + .85) + Math.sin(heading) * forward;
          const z = pos.z - Math.sin(heading) * side * (spec.width + .85) + Math.cos(heading) * forward;
          const floor = world.floor(x, z, pos.y);
          if (!floor || floor.wet || world.pushOut(x, z, 0, .3, .3, floor.height + .4, floor.height + EYE).hits.length) continue;
          parked = flight;
          return stand(x, floor.height, z, heading);
        }
        return ui.say('No room to get out');
      }
      stand(flight.pos.x, flight.pos.y, flight.pos.z, heading);
      grounded = false;
      const fast = Math.min(12, flight.speed);
      velocity.set(Math.sin(heading) * fast, -2, Math.cos(heading) * fast);
      person.add(canopy);
    } else if (nearPlane()) {
      flight = parked;
      parked = false;
      flight.board();
      enter('fly');
    } else if (nearCar()) {
      const { ride } = car;
      halt();
      car = null;
      ride.resume();
    } else if (depth(pos) > 3) {
      ui.say('Walk into a train through an open door');
    }
  }
  function getOut(ride = driving) {
    car = { ...ride.leave(), ride };
    const { position, yaw: heading, body, sides = [-1, 1, 2, 0] } = car;
    world.prepare(position);
    // Step out on the right, the driver's side, or wherever there is room.
    for (const angle of sides) {
      const a = heading + angle * Math.PI / 2, far = body[angle % 2 ? 0 : 1] + .65;
      const x = position.x + Math.sin(a) * far, z = position.z + Math.cos(a) * far;
      const floor = world.footing(x, z, position.y + .1);
      if (floor?.wet === false && !world.pushOut(x, z, 0, .3, .3, position.y + .5, position.y + EYE).hits.length) {
        return stand(x, floor.height, z, heading);
      }
    }
    ui.say('No room to get out');
    car = null;
    ride.resume();
  }
  function lookAround() {
    if (mode === 'look') {
      yaw = facing + Math.PI;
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
    leaveTrain();
    trains.hush();
    planes.hush();
    copter.hush();
    canopy.removeFromParent();
    dress();
    document.exitPointerLock?.();
  }
  function stop() {
    car = null;
    driving.tidy();
    cycling.tidy();
    if (!mode) return;
    halt();
    ui.enter();
    controls.enabled = true;
    camera.fov = 40;
    // Turn back to the orbit view around what is ahead.
    camera.getWorldDirection(ahead);
    // A narrow picture shows less, so step farther back.
    const drop = Math.max(20, altitude), away = Math.max(1, 1 / camera.aspect);
    controls.target.set(pos.x + ahead.x * drop, pos.y - altitude, pos.z + ahead.z * drop);
    camera.position.set(pos.x - ahead.x * 20 * away, pos.y + 30 * away, pos.z - ahead.z * 20 * away);
    camera.up.set(0, 1, 0);
    controls.update();
    redraw();
  }
  // Walk or fly from wherever the person is now.
  function go(name) {
    if (mode === 'look') lookAround();
    if (name === mode) return;
    if (name === 'walk') {
      if (driving.active) getOut();
      else if (cycling.active) getOut(cycling);
      else if (mode === 'fly') change();
      else startWalk(controls.target.x, controls.target.z);
    } else if (mode === 'walk') {
      if (nearPlane()) change();
      else if (!canopy.parent) launch(pos.x, pos.z, facing);
    } else {
      const { x, z } = controls.target, heading = driving.heading ?? cycling.heading ?? Math.atan2(x - camera.position.x, z - camera.position.z);
      driving.stop();
      cycling.stop();
      launch(x, z, heading);
    }
  }
  function getIn(ride = driving) {
    if (mode !== 'walk' || !nearCar() || car.ride !== ride) return false;
    change();
    return true;
  }
  addEventListener('keydown', e => {
    // The car has already dealt with a key that it used.
    if (!mode || ui.open || e.defaultPrevented) return;
    const action = { KeyR: 'restart', KeyQ: 'last', KeyE: 'next', KeyG: 'gear', KeyB: 'flaps', KeyL: 'landing' }[e.code];
    if (mode === 'fly' && action) {
      if (!e.repeat) command(action);
    } else if (['KeyF', 'KeyT', 'KeyV', 'KeyX'].includes(e.code)) {
      if (!e.repeat) ({ KeyF: change, KeyT: lookAround, KeyV: zoom, KeyX: crouch })[e.code]();
    } else keys.add(e.code);
    if (e.code === 'Space' || e.code.startsWith('Arrow')) e.preventDefault();
  });
  addEventListener('keyup', e => keys.delete(e.code));
  addEventListener('blur', () => keys.clear());
  canvas.addEventListener('pointermove', e => {
    if (!mode || ui.touch) return;
    quiet = 0;
    if (document.pointerLockElement === canvas) look(e.movementX * -.0022, e.movementY * -.0022);
    else if (e.buttons) look(e.movementX * .004, e.movementY * .004);
  });
  canvas.addEventListener('click', () => {
    if (mode && !ui.open) grab();
  });
  // It also refuses it, such as when the click was too long ago.
  document.addEventListener('pointerlockerror', () => {
    if (mode && !ui.open) ui.say('Click to look round with the mouse', 6000);
  });
  // The browser takes the first Escape to release the pointer, so open the menu then too.
  document.addEventListener('pointerlockchange', () => {
    if (mode && !ui.open && document.pointerLockElement !== canvas) ui.openMenu();
  });
  return {
    stop, getOut, getIn, go, startAt, startWalk, join, lookAround, pos, person, dress(index) {
      dressPerson(index);
      pilot.dress(index);
    },
    get active() { return Boolean(mode); },
    get flying() { return mode === 'fly'; },
    get walking() { return mode === 'walk' && !canopy.parent; },
    get aboard() { return aboard !== undefined; },
    get pose() { return seated ? 'sit' : crouched ? 'crouch' : 'stand'; },
    get heading() { return mode === 'fly' ? flight.yaw : mode === 'walk' ? facing : mode ? yaw + Math.PI : undefined; },
    // The way the camera looks, which a turning person does not disturb.
    get outlook() { return mode === 'fly' ? flight.yaw : yaw + Math.PI; },
    get flight() { return flight; },
    // The helicopter starts on the ground, where a walk would.
    get grounded() { return flight === copter; },
    get look() { return mode === 'fly' ? flight.look : stroll; },
    get kind() { return flight.kind; },
    // What other people see of this one. together.js sends it.
    get shape() {
      const shown = mode === 'look' ? back : mode;
      if (shown === 'walk' && aboard !== undefined && trains.sharing) {
        const { row, number, car: kind, x, y, z, yaw: heading } = trains.car;
        return { object: person, way: 'ride', kind, air: row, turn: number, pose: seated ? 'sit' : crouched ? 'crouch' : undefined, spot: { x: seated?.x ?? x, y, z: seated?.z ?? z, facing: turnTo((seated ? heading + seated.facing : facing) - heading) } };
      }
      return shown === 'walk' ? { object: person, way: 'walk', kind: 0, turn: 0, air: !grounded, pose: crouched ? 'crouch' : undefined } :
        shown === 'fly' && { object: flight.plane, way: 'fly', kind: flight.spec.id, turn: 0, air: !flight.landed };
    },
    step(by) {
      if (mode === 'fly') command(by > 0 ? 'next' : 'last');
      else choose(by);
      redraw();
    },
    restart: () => command('restart'),
    resume() { if (mode) grab(); }
  };
}
