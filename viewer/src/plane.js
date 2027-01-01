import * as THREE from 'three';
import { aircraft, buildAircraft } from './aircraft.js';
import { setupBoom, setupLook } from './pad.js';
import { setupPlaneSound } from './plane-sound.js';

const { clamp, damp, smoothstep } = THREE.MathUtils;
const gravity = 9.81;
// Lift that a wing gives before it stalls, upside down too, and what full flaps add.
const LIFT = 1.44, INVERTED = -1.1, FLAPS = .9;
const wrap = a => Math.atan2(Math.sin(a), Math.cos(a));
const Y = new THREE.Vector3(0, 1, 0);

export function setupPlane({ world, scene, camera, area, highest, muted }) {
  const middle = { x: (area.west + area.east) / 2, z: (area.north + area.south) / 2 };
  const models = aircraft.map(buildAircraft);
  const plane = new THREE.Group(), pos = plane.position, eye = new THREE.Vector3(), aim = new THREE.Vector3();
  const start = new THREE.Vector3(), look = setupLook(-1.1, .9), boom = setupBoom(world), sound = setupPlaneSound();
  let kind = 0, model, spec, heading, yaw, pitch, roll, speed, path, throttle, trim, landed, above, shake, warning, stalled;
  let stick, pull, rudder, gear, down, wheels, flap, setting, steer, returning, rolling, pitching, hold, approach, backing, free, calm, time = 0;
  // In the air the attitude is a rotation and the velocity a vector. yaw, pitch, roll and path are read from them.
  const attitude = plane.quaternion, velocity = new THREE.Vector3(), way = new THREE.Vector3();
  const ahead = new THREE.Vector3(), up = new THREE.Vector3(), port = new THREE.Vector3();
  const force = new THREE.Vector3(), turning = new THREE.Vector3(), side = new THREE.Vector3(), spin = new THREE.Quaternion();
  // Where the camera looks, its own up and how fast it swings level.
  const chase = new THREE.Vector3(), over = new THREE.Vector3(), frame = new THREE.Quaternion(), level = new THREE.Quaternion();
  const basis = new THREE.Matrix4(), seen = new THREE.Quaternion();
  let view, twist, wasBehind;
  // A soft shadow straight below shows how high the plane is, whatever the sun does.
  const mark = new THREE.Mesh(new THREE.CircleGeometry(1, 32).rotateX(-Math.PI / 2), new THREE.MeshBasicMaterial({
    color: 0, transparent: true, depthWrite: false, polygonOffset: true, polygonOffsetFactor: -4, polygonOffsetUnits: -40,
    blending: THREE.CustomBlending, blendEquationAlpha: THREE.MaxEquation }));

  // Point the plane by angles, on the ground and at the start.
  const euler = new THREE.Euler(0, 0, 0, 'YXZ');
  function pose() {
    attitude.setFromEuler(euler.set(-pitch, yaw, -roll));
    axes();
  }
  function axes() {
    ahead.set(0, 0, 1).applyQuaternion(attitude);
    up.set(0, 1, 0).applyQuaternion(attitude);
    port.set(1, 0, 0).applyQuaternion(attitude);
  }
  function measure() {
    axes();
    speed = velocity.length();
    if (speed > .01) way.copy(velocity).divideScalar(speed);
    // Straight up or down there is no heading. Keep the last one.
    if (Math.hypot(ahead.x, ahead.z) > .1) yaw = Math.atan2(ahead.x, ahead.z);
    pitch = Math.asin(clamp(ahead.y, -1, 1));
    roll = Math.atan2(-port.y, up.y);
    path = Math.asin(clamp(way.y, -1, 1));
  }

  // Force per unit mass for a coefficient of one, and full thrust at this speed.
  const pressure = v => .6125 * spec.area * v * v / spec.mass;
  const thrust = v => spec.thrust / spec.mass * Math.max(0, 2 - 1.5 * v / spec.max);
  function begin(x, y, z, angle) {
    spec = aircraft[kind];
    model = models[kind];
    plane.clear().add(model.plane);
    pos.set(x, y, z);
    yaw = angle;
    pitch = roll = path = shake = warning = stick = pull = rudder = steer = flap = rolling = pitching = free = calm = 0;
    pose();
    setting = wheels = undefined;
    down = Boolean(spec.fixed);
    gear = Number(down);
    speed = hold = spec.cruise;
    velocity.copy(way.copy(ahead)).multiplyScalar(speed);
    // A safe speed to land at, 30% above the stall with full flaps.
    approach = 1.3 * Math.sqrt(gravity / pressure(1) / (LIFT + FLAPS));
    trim = gravity / pressure(speed);
    throttle = pressure(speed) * (spec.drag + spec.induced * trim ** 2) / thrust(speed);
    landed = stalled = returning = backing = false;
    look.reset();
    world.prepare(pos, y < 100);
    above = y - (world.floor(x, z, y)?.height ?? 5) - spec.wheels;
    place(0);
  }
  // Clear the building cells along the first ten seconds of flight, including a turn near the boundary.
  function launch(x, z, angle) {
    const run = aircraft[kind].cruise * 10;
    const ahead = new THREE.Vector3(x + run * Math.sin(angle), 0, z + run * Math.cos(angle));
    if (ahead.x < area.west || ahead.x > area.east || ahead.z < area.north || ahead.z > area.south) {
      angle = Math.atan2(middle.x - x, middle.z - z);
      ahead.set(x + run * Math.sin(angle), 0, z + run * Math.cos(angle));
    }
    const route = new THREE.Box3().setFromPoints([start.set(x, 0, z), ahead]).expandByScalar(100);
    route.max.y = 1000;
    const y = Math.max(165, highest(route) + 55);
    start.set(x, y, z);
    heading = angle;
    begin(x, y, z, angle);
  }
  function blocks(x, z) {
    const left = (x - pos.x) * Math.cos(yaw) - (z - pos.z) * Math.sin(yaw);
    const along = (x - pos.x) * Math.sin(yaw) + (z - pos.z) * Math.cos(yaw);
    if (Math.abs(left) < spec.width + .3 && along > -spec.tail - .3 && along < spec.nose + .3) return true;
    return !spec.fixed && Math.abs(left) < spec.wing.at(-1)[0] && along > -2.4 && along < spec.wing[0][2] + .3;
  }
  function command(action) {
    if (action === 'gear') {
      if (spec.fixed) return 'Fixed wheels';
      if (landed) return 'Wheels down';
      wheels = wheels === undefined ? true : wheels ? false : undefined;
      return wheels === undefined ? 'Wheels automatic' : wheels ? 'Wheels down' : 'Wheels up';
    }
    // The flaps set themselves until the pilot chooses. The fourth press hands them back.
    if (action === 'flaps') {
      setting = setting === undefined ? 0 : setting < 2 ? setting + 1 : undefined;
      return 'Flaps ' + (setting === undefined ? 'automatic' : setting * 15 + '°');
    }
  }
  function move(dt, input) {
    const rate = input.keyboard ? 6 : 14, { power } = input;
    stick = damp(stick, input.turn, rate, dt);
    pull = damp(pull, input.climb, rate, dt);
    rudder = damp(rudder, input.rudder, 9, dt);
    free = Math.max(Math.abs(input.turn), Math.abs(input.climb), Math.abs(input.rudder)) > .04 ? 0 : free + dt;
    // Help with landing only a plane that has flown upright and about level for a moment.
    calm = up.y > .8 && Math.abs(ahead.y) < .4 ? calm + dt : 0;
    const steady = calm > 1, landing = steady && above < 150 && (power < -.05 || speed < approach * 1.5);
    // Let go of both and the engine holds the speed. On the ground it idles.
    if (Math.abs(power) > .05) hold = clamp(speed, approach, spec.cruise);
    const cl1 = gravity / pressure(hold), needed = pressure(hold) * (spec.drag + spec.induced * cl1 ** 2 +
      .085 * flap + (spec.fixed ? 0 : .032 * gear)) / thrust(hold);
    const idle = landed ? 0 : clamp(needed + .05 * (hold - speed), 0, .8);
    // Even with L2 held, a little power keeps the plane in the air at the speed for landing. Just above the ground it goes.
    const kept = landed || !steady ? 0 : .6 * needed * smoothstep(above, 3, 12) * (1 - smoothstep(speed, approach * .93, approach * 1.04));
    throttle = damp(throttle, power > 0 ? idle + (1 - idle) * power : Math.max(kept, idle * (1 + power)), power ? 3 : 1.5, dt);
    // Flaps and wheels come out by themselves on the way in.
    const wanted = setting !== undefined ? setting / 2 : landed ? (power > 0 ? .5 : flap)
      : steady ? 1 - smoothstep(speed, approach * 1.12, approach * 1.55) : 0;
    flap += clamp(wanted - flap, -dt * .4, dt * .4);
    if (landed || spec.fixed) down = true;
    else if (wheels !== undefined) down = wheels;
    else if (steady && above < 45 && path < -.01 && (power < 0 || speed < approach * 1.5)) down = true;
    else if (above > 65) down = false;
    gear += clamp(Number(down) - gear, -dt * .65, dt * .65);

    // Angle of attack is the difference between the nose and the flight path, and slip is the same sideways.
    const q = pressure(speed), base = trim + FLAPS * flap;
    const stall = Math.sqrt(gravity / pressure(1) / (LIFT + FLAPS * flap));
    // The wing's lift changes slightly at speed.
    const limit = LIFT * (1 + (spec.bite - 1) * smoothstep(speed, approach * 1.3, approach * 2)) + FLAPS * flap;
    const along = landed ? 1 : way.dot(ahead);
    const attack = landed ? pitch : Math.atan2(-way.dot(up), along), slip = landed ? 0 : Math.atan2(way.dot(port), Math.abs(along));
    const raw = base + 5.1 * attack, cl = stalled ? .8 * Math.sin(2 * attack) : clamp(raw, INVERTED, limit);
    // Close to the ground the air under the wing carries the plane, and it drags less.
    const cushion = up.y > .8 ? 1 - smoothstep(above, 1, spec.wing.at(-1)[0] * 2.4) : 0;
    const drag = spec.drag + spec.induced * cl * cl * (1 - .55 * cushion) + .085 * flap + (spec.fixed ? 0 : .032 * gear) +
      .5 * Math.sin(slip) ** 2 + (stalled ? .9 * Math.sin(attack) ** 2 : 0) + .05 * smoothstep(speed, spec.max, spec.max * 1.4);
    // L2 also opens the air brakes, down to the speed for landing.
    const brakes = .18 * Math.max(0, -power) * smoothstep(speed, approach, approach * 1.4);
    if (landed) return taxi(dt, thrust(speed) * throttle - q * (drag + brakes), power, q * cl > gravity, stall);
    steer = 0;

    // The air shakes the wing before it lets go. A stall ends once the nose has fallen and the speed is back.
    const slow = 1 - smoothstep(speed / stall, 1, 1.2);
    warning = Math.max(slow * smoothstep(up.y, 0, .5), smoothstep(cl / limit, .85, 1) * (speed > stall * 1.5 ? .4 : 1));
    if (raw > limit * 1.08 || raw < INVERTED * 1.3 || Math.abs(slip) > 1.2) stalled = true;
    if (stalled && speed > stall * 1.12 && raw < limit * .8 && raw > INVERTED * .8 && Math.abs(slip) < .3) stalled = false;

    // Lift acts along the plane's own up, across the flight path. The fuselage gives some sideways when it slips.
    force.copy(up).addScaledVector(way, -up.dot(way)).normalize().multiplyScalar(q * cl);
    side.copy(port).addScaledVector(way, -port.dot(way));
    force.addScaledVector(side, -1.5 * q * Math.sin(slip));
    force.y -= gravity;
    // Catch a sinking plane near the ground, as far as the air there can. A dive still goes through it.
    const caught = Math.min(6, Math.max(0, -velocity.y - 1 - above * .4) * 2.2) * cushion *
      (1 - smoothstep(-pitch, .12, .3)) * smoothstep(speed, stall * .8, stall) * (1 - smoothstep(speed, approach * 1.6, approach * 2));
    force.y += caught;

    // How fast these forces turn the flight path. The nose follows it, and the pilot adds to that.
    turning.crossVectors(way, force).divideScalar(Math.max(speed, 12));
    let climbRate = -turning.dot(port), yawRate = turning.dot(up) + 2.5 * slip + .75 * rudder, turnRate;
    if (stalled) {
      // The nose falls towards the way the plane moves, or straight down if it hardly moves.
      const fall = smoothstep(speed, stall * .2, stall * .5);
      side.set(0, -1, 0).lerp(way, fall).normalize();
      const across = turning.crossVectors(ahead, side), angle = Math.atan2(across.length(), ahead.dot(side));
      if (across.lengthSq() < 1e-4) across.copy(port);
      across.normalize().multiplyScalar(Math.min(1.5, 2.4 * angle));
      climbRate = -across.dot(port) + .15 * spec.pitch * pull;
      yawRate = across.dot(up);
    } else {
      // The stick asks for lift. In the middle, the plane gets what it takes to hold its path, upside down too. Once the
      // pilot lets go of an upright plane, it goes level. Without power it sinks instead, and keeps a safe speed.
      const least = approach * (power < 0 ? 1.08 : .92);
      const goal = !free || up.y < 0 ? path : power > .5 && above < 40 && speed > stall * 1.15 ? .07 : clamp((speed - least) / least * 1.1, -.12, 0);
      const need = clamp((gravity * Math.cos(path) + (goal - path) * 1.2 * speed) / Math.max(.4, Math.abs(Math.cos(roll))) / q, -.3,
        Math.min(limit * .8, 3 * gravity / q));
      const middle = Math.max(INVERTED * .8, Math.sign(up.y) * need * smoothstep(Math.abs(up.y), .2, .5));
      // The stick is calmer on the way in to land. Full stick stays just below the stall while there is speed.
      const most = pull > 0 ? limit * (.96 + .24 * (1 - smoothstep(speed, stall * 1.05, stall * 1.25))) : INVERTED;
      const lift = middle + (most - middle) * Math.abs(pull) * (landing && power < 0 ? .5 : .8 + .2 * pull * pull);
      climbRate += clamp(((lift - base) / 5.1 - attack) * 4.5, -1.7 * spec.pitch, 1.7 * spec.pitch);
    }
    // Hands off, a plane that is nearly upright goes level. Otherwise it waits, and then rolls back the short way.
    // On the way in to land, low and slow or braking, it goes level as soon as the stick is in the middle sideways.
    if (landing && Math.abs(input.turn) < .04 && Math.abs(roll) < .8) turnRate = -roll * 1.35;
    else if (free) turnRate = Math.abs(roll) < .8 ? -roll * 1.35 : free > .9 ? -Math.sign(roll) * Math.min(.9, spec.bank) * smoothstep(Math.cos(pitch), .1, .4) : 0;
    else turnRate = stick * (spec.bank + (spec.roll - spec.bank) * Math.abs(stick) ** 3 * smoothstep(speed, approach, spec.cruise * .9)) * (stalled ? .3 : 1);
    if (landing) turnRate -= .8 * roll * cushion;
    // A wing tip that brushes the ground pushes the wing level.
    const [reach, rise] = spec.wing.at(-1);
    const brush = above < 5 && Math.abs(roll) < .6 && above + spec.wheels + rise < reach * Math.abs(Math.sin(roll)) + .6;
    if (brush) turnRate = -roll * 6;
    // Steer back towards the city outside the map. Give the faster planes a tighter turn here.
    const out = Math.max(area.west - pos.x, pos.x - area.east, area.north - pos.z, pos.z - area.south);
    if (out > 100) returning = true;
    if (returning) {
      const home = wrap(Math.atan2(middle.x - pos.x, middle.z - pos.z) - yaw);
      free += dt;
      turnRate = clamp((clamp(home * 2, -.95, .95) - roll) * 3, -1.5, 1.5);
      spin.setFromAxisAngle(Y, clamp(home, -.5, .5) * dt);
      velocity.applyQuaternion(spin);
      attitude.premultiply(spin);
      if (out < 0) returning = false;
    }
    // Weight. The plane takes a moment to start and to stop rolling, and a heavy one takes longer.
    rolling = damp(rolling, turnRate, brush ? 25 : 6 * spec.bank ** .5, dt);
    pitching = damp(pitching, climbRate, 9 * (spec.pitch / .3) ** .5, dt);
    time += dt;
    const buffet = warning * warning * .05;
    if (warning > .3) shake = Math.max(shake, warning * .16);
    // Turn about the plane's own axes.
    turning.set(-pitching - buffet * 4 * Math.sin(time * 43), yawRate, -rolling - buffet * 5 * Math.sin(time * 31));
    const angle = turning.length() * dt;
    if (angle > 1e-9) attitude.multiply(spin.setFromAxisAngle(turning.normalize(), angle)).normalize();

    force.addScaledVector(ahead, thrust(speed) * throttle).addScaledVector(way, -q * (drag + brakes));
    velocity.addScaledVector(force, dt);
    if (pos.y > 1150) velocity.y = Math.min(velocity.y, (1200 - pos.y) * .5);
    measure();
  }
  // Roll on the wheels. L2 brakes, and after a stop a new press backs up.
  function taxi(dt, accel, power, lifting, stall) {
    if (power > -.05) backing = !speed;
    if (backing && power < -.05) speed = damp(speed, 2.2 * power, 1.5, dt);
    else {
      const slow = .6 + 7 * Math.max(0, -power);
      speed = speed < 0 ? Math.min(0, speed + 3 * dt) : Math.max(0, speed + (accel - slow) * dt);
    }
    steer = clamp(rudder + stick, -1, 1) * .9 / (1 + Math.abs(speed) * .16);
    yaw += steer * clamp(speed / Math.abs(spec.front - spec.axle), -2, 2) * dt;
    pitch = damp(pitch, Math.max(0, pull) * .155 * smoothstep(speed, stall * .7, stall), 5, dt);
    roll = damp(roll, 0, 8, dt);
    warning = rolling = pitching = 0;
    if (lifting && power > 0 && speed > stall * 1.04 && (pull > .08 || speed > approach * 1.2)) {
      landed = false;
      path = .048;
      calm = 2;
    }
    pose();
    velocity.copy(way.set(Math.sin(yaw) * Math.cos(path), Math.sin(path), Math.cos(yaw) * Math.cos(path))).multiplyScalar(speed);
  }
  // Check the whole fuselage and a second box across the wings. Never rotate a hit box
  // away from a wall after checking it. A new orientation can put the tail straight through.
  function blocked() {
    const { nose, tail, width, top, wing } = spec, flat = Math.max(.3, Math.cos(pitch)), flipped = up.y < 0;
    const drop = Math.sin(pitch), bank = Math.abs(Math.sin(roll)), span = wing.at(-1)[0], dx = Math.sin(yaw), dz = Math.cos(yaw);
    const low = pos.y - Math.max(gear * spec.wheels, flipped ? top : .88, tail * drop, -nose * drop + .5);
    const high = pos.y + Math.max(flipped ? .88 : top - tail * drop, 1.1 + nose * drop, -tail * drop);
    const offset = (nose - tail) / 2 * flat;
    if (world.pushOut(pos.x + dx * offset, pos.z + dz * offset, yaw, width + bank * top, (nose + tail) / 2 * flat, low, high).hits.length) return true;
    const base = pos.y + wing[0][1] * up.y, rise = bank * span + 1.6 * Math.abs(drop);
    if (world.pushOut(pos.x, pos.z, yaw, Math.max(1, span * Math.abs(Math.cos(roll))), 3, Math.min(pos.y - .5, base - rise - .2),
        Math.max(pos.y + .75, base + rise + .54)).hits.length) return true;
    if (above > 15 && pos.y > 70) return false;
    for (const [along, out, lift, h] of [[-tail, 0, .22, top - .22], [nose, 0, 0, .5], [0, span, wing[0][1], .35], [0, -span, wing[0][1], .35]]) {
      const x = pos.x + ahead.x * along + port.x * out, z = pos.z + ahead.z * along + port.z * out;
      const y = pos.y + ahead.y * along + port.y * out + up.y * lift;
      // A wing tip may brush the ground in a landing, or a bank beside the road.
      const room = out && above < 5 && Math.abs(roll) < .6 ? -.8 : .2;
      if (world.ceiling(x, z, y - .15) < y + h || world.floor(x, z, y + .8)?.height > y - room) return true;
    }
    return false;
  }
  function step(dt, input, pad) {
    world.prepare(pos, pos.y < 100);
    let impact = 0;
    // Fly in short, equal steps, so that a slow computer flies the same plane.
    const parts = Math.max(1, Math.round(dt * 120));
    for (let i = 0; i < parts; i++) {
      const hit = part(dt / parts, input);
      if (hit.crash) return hit;
      impact = Math.max(impact, hit.impact);
    }
    shake *= Math.exp(-7 * dt);
    look.follow(dt, pad);
    place(dt);
    const rolling = landed ? Math.min(1, Math.abs(speed) / 40) : 0;
    if (muted() || document.hidden) sound.hush();
    else sound.play(spec.fixed, enginePower(), Math.abs(speed), rolling, impact, camera.position.distanceTo(pos));
    return { impact, warning, rolling: speed > 0 ? rolling : 0 };
  }
  function part(dt, input) {
    const turned = yaw;
    move(dt, input);
    const steps = Math.max(1, Math.ceil(Math.abs(speed) * dt / .5));
    let impact = 0;
    // Stand still again where the plane stood before.
    const halt = (x, y, z) => {
      pos.set(x, y, z);
      yaw = turned;
      shake = impact = Math.min(1, Math.abs(speed) * .1);
      speed = above = 0;
      velocity.set(0, 0, 0);
      pose();
    };
    for (let i = 0; i < steps; i++) {
      const { x, y: before, z } = pos;
      pos.addScaledVector(velocity, dt / steps);
      const wheels = up.y < .3 ? spec.top : spec.wheels - spec.axle * Math.sin(pitch);
      // Look beside a crack between two triangles of ground.
      const floor = world.floor(pos.x, pos.z, before + .3) ?? world.floor(pos.x + .1, pos.z + .1, before + .3);
      above = pos.y - wheels - (floor?.height ?? 5);
      if (world.ceiling(pos.x, pos.z, before - .2) < pos.y + 1.12) return { crash: true };
      // A slow plane stops at a wall, at water and at a drop. Only a fast one goes over the edge.
      const edge = landed && (!floor || floor.wet || above > .95), slow = landed && Math.abs(speed) < 14;
      if (slow && (edge || above < -.6)) {
        halt(x, before, z);
        break;
      }
      if (edge) landed = false;
      if (above < -.85) return { crash: true };
      if (landed || above <= 0) {
        pos.y -= above;
        above = 0;
        if (!landed) {
          const sink = Math.max(0, -velocity.y);
          if (sink > 10 || Math.abs(roll) > .6 || pitch < -.35 || pitch > .6) return { crash: true };
          if (!floor || floor.wet) {
            velocity.multiplyScalar(Math.exp(-dt / steps));
            velocity.y = Math.max(0, velocity.y);
            if (pitch < 0) {
              pitch = 0;
              pose();
            }
            measure();
            if (speed < 18) return { crash: true };
          } else {
            // Too fast for the wheels to come out in time. Skip off the ground, or crash.
            if (!down && sink > 3) return { crash: true };
            shake = impact = Math.min(1, .15 + sink * .1);
            stalled = false;
            warning = 0;
            velocity.y = !down ? speed * .03 : sink > 3 ? Math.min(2.4, sink * .32) : 0;
            measure();
            if (down && sink <= 3) {
              landed = true;
              gear = 1;
              backing = false;
              path = 0;
            }
          }
        }
      }
      if (blocked()) {
        if (!slow) return { crash: true };
        halt(x, before, z);
        break;
      }
    }
    return { impact };
  }
  const enginePower = () => landed && !speed && throttle < .02 ? 0 : .42 + throttle * .58;
  function place(dt) {
    model.animate(dt, { roll: stick * .38, pitch: pull * .4, rudder: -rudder * .45, flaps: -flap * .61, steer },
      gear, landed ? speed * dt : 0, enginePower());
    // Follow the flight path, or the nose when the plane hardly moves.
    if (landed) aim.set(Math.sin(yaw), 0, Math.cos(yaw));
    else aim.copy(ahead).lerp(way, smoothstep(speed, approach * .4, approach * .75)).normalize();
    if (!dt) {
      chase.copy(aim);
      over.copy(Y);
      view = yaw;
      twist = 0;
    }
    spin.setFromUnitVectors(chase, aim);
    const gap = chase.angleTo(aim);
    spin.slerp(level.identity(), 1 - Math.min(1 - Math.exp(-5 * dt), 3 * dt / Math.max(gap, 1e-6)));
    chase.applyQuaternion(spin).normalize();
    over.applyQuaternion(spin).addScaledVector(chase, -over.dot(chase)).normalize();
    // Swing the camera level about its line of sight, but not while it looks straight up or down. So the horizon
    // stays level in a roll, and the camera turns over once at the top of a loop.
    side.copy(Y).addScaledVector(chase, -chase.y);
    let lean = Math.atan2(force.crossVectors(over, side).dot(chase), over.dot(side));
    if (Math.abs(lean) > 2.6 && twist) lean = Math.sign(twist) * Math.abs(lean);
    twist = damp(twist, clamp(lean * 1.6, -1.7, 1.7) * smoothstep(side.length(), .25, .7), 6, dt);
    over.applyAxisAngle(chase, twist * dt);
    view += clamp(wrap(yaw - view) * (1 - Math.exp(-5 * dt)), -3 * dt, 3 * dt);
    // Looking sideways or back, keep the horizon level.
    const turn = look.behind ? Math.PI : look.yaw;
    frame.setFromRotationMatrix(basis.makeBasis(side.crossVectors(chase, over), over, force.copy(chase).negate()));
    level.setFromAxisAngle(Y, view + Math.PI);
    frame.slerp(level, Math.max(Math.min(1, 1 - Math.cos(turn)), .22 * smoothstep(over.y, .3, .9)));
    frame.multiply(spin.setFromAxisAngle(Y, turn)).multiply(spin.setFromAxisAngle(side.set(1, 0, 0), look.behind ? 0 : look.pitch));
    if (dt && look.behind === wasBehind) seen.rotateTowards(frame, 6 * dt);
    else seen.copy(frame);
    wasBehind = look.behind;
    const far = (spec.wing.at(-1)[0] * 2.6 + speed * .027) * look.zoom;
    const sight = side.set(0, 0, -1).applyQuaternion(seen), top = force.set(0, 1, 0).applyQuaternion(seen);
    eye.copy(pos).addScaledVector(sight, -far).addScaledVector(top, .23 * far);
    aim.copy(pos).y += 1;
    if (shake > .01) eye.addScaledVector(new THREE.Vector3().randomDirection(), shake * .3);
    const ground = world.floor(eye.x, eye.z, pos.y + 1)?.height;
    if (ground !== undefined) eye.y = Math.max(eye.y, ground + .8);
    camera.position.copy(boom(aim, eye, .7, dt));
    camera.up.copy(top);
    camera.lookAt(aim.copy(pos).addScaledVector(sight, far).addScaledVector(top, 1.4));
    camera.rotateZ(-.3 * port.dot(top));
    camera.up.copy(Y);
    camera.fov = damp(camera.fov, 51 + Math.min(15, speed * .14), 3, dt);
    const below = !landed && above < 70 && plane.parent ? world.floor(pos.x, pos.z, pos.y)?.height : undefined;
    mark.visible = below !== undefined;
    if (!mark.visible) return;
    mark.position.set(pos.x, below + .08, pos.z);
    mark.scale.setScalar(spec.wing.at(-1)[0] * (.55 + above * .008));
    mark.material.opacity = .42 * (1 - above / 70);
  }
  // The figures for the pilot, and a warning only when one is needed.
  function figures() {
    if (landed) return { speed: Math.abs(speed) };
    const sink = -velocity.y, near = up.y > .7 && above < 200 && (sink > .5 || speed < approach * 1.4) && speed < approach * 2.2, steep = above < 60 && sink > 5;
    return { speed, height: Math.max(0, above), climb: sink > .5 ? -1 : sink < -.5 ? 1 : 0, steep,
      hint: near ? 'Land at ' + Math.round(approach * 3.6) + ' km/h' : '',
      warning: stalled ? 'Stall · push forward' : warning > .1 && speed < approach * 1.2 ? 'Too slow' : returning ? 'Turning back to the city'
        : steep && near ? 'Sinking too fast' : above < 30 && sink > .5 && near && speed > approach * 1.5 ? 'Too fast to land' : '' };
  }
  return { plane, mark, get model() { return model; }, pos, look, begin, launch, step, command, figures, blocks, hush: sound.hush, board() { kind = aircraft.indexOf(spec); },
    pick(i) { kind = i; }, restart() { launch(start.x, start.z, heading); }, crash() { launch(pos.x, pos.z, yaw); },
    get index() { return kind; }, get kind() { return aircraft[kind].name; },
    get yaw() { return yaw; }, get above() { return above; },
    get speed() { return speed; }, get landed() { return landed; }, get spec() { return spec; } };
}
