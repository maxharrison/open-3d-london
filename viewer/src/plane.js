import * as THREE from 'three';
import { aircraft, buildAircraft } from './aircraft.js';

const { clamp, damp, smoothstep } = THREE.MathUtils;
const gravity = 9.81;
const wrap = a => Math.atan2(Math.sin(a), Math.cos(a));

export function setupPlane({ world, scene, camera, width, height, menu }) {
  const models = aircraft.map(buildAircraft);
  const plane = new THREE.Group(), pos = plane.position, eye = new THREE.Vector3(), aim = new THREE.Vector3();
  const start = new THREE.Vector3();
  let model, spec, heading, yaw, pitch, roll, speed, path, throttle, trim, landed, above, view, tilt, shake, warning, stalled;
  let stick, pull, rudder, gear, down, flap, setting, steer, returning, recovery;
  plane.rotation.order = 'YXZ';

  // Force per unit mass for a coefficient of one, and full thrust at this speed.
  const pressure = v => .6125 * spec.area * v * v / spec.mass;
  const thrust = v => spec.thrust / spec.mass * (1 - .5 * v / spec.max);
  function begin(x, y, z, angle) {
    spec = aircraft[menu.selectedIndex];
    model = models[menu.selectedIndex];
    plane.clear().add(model.plane);
    pos.set(x, y, z);
    yaw = view = angle;
    pitch = roll = path = shake = tilt = warning = stick = pull = rudder = steer = flap = setting = 0;
    down = Boolean(spec.fixed);
    gear = Number(down);
    speed = spec.cruise;
    trim = gravity / pressure(speed);
    throttle = pressure(speed) * (spec.drag + spec.induced * trim ** 2) / thrust(speed);
    landed = stalled = returning = recovery = false;
    world.prepare(pos, y < 100);
    above = y - (world.floor(x, z, y)?.height ?? 5) - spec.wheels;
    place(1, 0, 0);
  }
  // Clear the building cells along the first ten seconds of flight, including a turn near the boundary.
  function launch(x, z, angle) {
    const run = aircraft[menu.selectedIndex].cruise * 10;
    const ahead = new THREE.Vector3(x + run * Math.sin(angle), 0, z + run * Math.cos(angle));
    if (ahead.x < 0 || ahead.x > width || ahead.z < 0 || ahead.z > height) {
      angle = Math.atan2(width / 2 - x, height / 2 - z);
      ahead.set(x + run * Math.sin(angle), 0, z + run * Math.cos(angle));
    }
    const buildings = scene.children.find(child => child.userData.kind === 'buildings');
    let y = buildings ? 165 : 360;
    const route = new THREE.Box3().setFromPoints([start.set(x, 0, z), ahead]).expandByScalar(100);
    for (const cell of buildings?.children ?? []) {
      if (!cell.geometry) continue;
      if (!cell.geometry.boundingBox) cell.geometry.computeBoundingBox();
      const box = cell.geometry.boundingBox;
      if (box.intersectsBox(route)) y = Math.max(y, box.max.y + 55);
    }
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
    if (action === 'gear' && !landed && !spec.fixed) down = !down;
    if (action === 'flaps') setting = (setting + 1) % 3;
    if (action === 'next') menu.selectedIndex = (menu.selectedIndex + 1) % aircraft.length;
    if (action === 'change' || action === 'next') launch(pos.x, pos.z, yaw);
    if (action === 'restart') launch(start.x, start.z, heading);
  }
  function move(dt, input) {
    const rate = input.keyboard ? 7 : 16;
    stick = damp(stick, input.turn, rate, dt);
    pull = damp(pull, input.climb, rate, dt);
    rudder = damp(rudder, input.rudder, 9, dt);
    throttle = clamp(throttle + input.power * .47 * dt, 0, 1);
    gear += clamp(Number(down) - gear, -dt * .65, dt * .65);
    flap += clamp(setting / 2 - flap, -dt * .52, dt * .52);

    // Angle of attack is the difference between the nose and the flight path.
    const q = pressure(speed), limit = 1.44 + .58 * flap;
    const stall = Math.sqrt(gravity / pressure(1) / limit);
    const cl = clamp(trim + 5.1 * (pitch - path) + .58 * flap, -.85, limit);
    const drag = spec.drag + spec.induced * cl * cl + .085 * flap + (spec.fixed ? 0 : .032 * gear);
    const accel = thrust(speed) * throttle - q * drag - gravity * Math.sin(path);
    if (landed) {
      steer = clamp(rudder + stick, -1, 1) * .58 / (1 + speed * .14);
      yaw += steer * Math.min(speed / Math.abs(spec.front - spec.axle), 2) * dt;
      speed = Math.max(0, speed + (accel - .32 - 4.7 * input.brake) * dt);
      const rest = spec.tailwheel ? .18 * (1 - smoothstep(speed, 5, 25)) : 0;
      pitch = damp(pitch, rest + Math.max(0, pull) * .155 * smoothstep(speed, stall * .7, stall), 5, dt);
      roll = damp(roll, 0, 8, dt);
      if (q * cl > gravity && speed > stall * 1.04 && pull > .08) {
        landed = false;
        path = .048;
      }
      return;
    }
    steer = 0;
    // Ease off at high incidence. If the wing stalls, let the nose fall until airspeed returns.
    warning = Math.max(1 - smoothstep(speed / stall, 1, 1.17), smoothstep(cl / limit, .82, 1));
    if (cl >= limit || speed < stall) stalled = true;
    if (stalled && speed > stall * 1.16 && cl < limit * .72) {
      stalled = false;
      recovery = true;
    }
    if (stalled) {
      pitch = damp(pitch, Math.max(-.53, path - .08), 2.4, dt);
      roll = damp(roll, 0, 2.7, dt);
    } else {
      if (recovery) {
        pitch = damp(pitch, 0, 1.4, dt);
        if (Math.abs(pitch) < .006 || Math.abs(pull) > .1) recovery = false;
      }
      const authority = pull > 0 ? 1 - .87 * smoothstep(cl / limit, .64, 1) : .72;
      pitch = clamp(pitch + spec.pitch * pull * authority * dt, -.87, .78);
      roll += spec.bank * stick * dt;
      roll = damp(clamp(roll, -1.17, 1.17), 0, 1.35 * (1 - smoothstep(Math.abs(stick), 0, .1)), dt);
    }
    const lift = q * cl * (stalled ? .55 : 1);
    speed = clamp(speed + accel * dt, stall * .62, spec.max);
    path = clamp(path + (lift * Math.cos(roll) - gravity * Math.cos(path)) * dt / speed, -1.05, .8);
    yaw += (lift * Math.sin(roll) / speed + rudder * .21) * dt;
    // Steer back towards the city outside the map. Give the faster planes a tighter turn here.
    const out = Math.max(-pos.x, pos.x - width, -pos.z, pos.z - height);
    if (out > 100) returning = true;
    if (returning) {
      const home = wrap(Math.atan2(width / 2 - pos.x, height / 2 - pos.z) - yaw);
      roll = damp(roll, clamp(home * 2, -.95, .95), 4, dt);
      yaw += clamp(home, -.5, .5) * dt;
      if (out < 0) returning = false;
    }
  }
  // Check the whole fuselage and a second box across the wings. Never rotate a hit box
  // away from a wall after checking it. A new orientation can put the tail straight through.
  function blocked(dx, dz) {
    const { nose, tail, width, top, wing } = spec;
    const drop = Math.sin(pitch), bank = Math.abs(Math.sin(roll)), span = wing.at(-1)[0];
    const low = pos.y - Math.max(gear * spec.wheels, .88, tail * drop, -nose * drop + .5);
    const high = pos.y + Math.max(top - tail * drop, (spec.tailwheel ? 1.56 : 1.1) + nose * drop);
    const offset = (nose - tail) / 2;
    if (world.pushOut(pos.x + dx * offset, pos.z + dz * offset, yaw, width + bank * top, (nose + tail) / 2, low, high).hits.length) return true;
    const base = pos.y + wing[0][1], rise = bank * span + 1.6 * Math.abs(drop);
    if (world.pushOut(pos.x, pos.z, yaw, span, 3, Math.min(pos.y - .5, base - rise - .2),
        Math.max(pos.y + .75, base + rise + .54)).hits.length) return true;
    if (above > 15 && pos.y > 70) return false;
    for (const [along, side, y, h] of [[-tail, 0, pos.y - tail * drop + .22, top - .22], [nose, 0, pos.y + nose * drop, .5],
      [0, span, base - span * Math.sin(roll), .35], [0, -span, base + span * Math.sin(roll), .35]]) {
      const x = pos.x + dx * along + dz * side, z = pos.z + dz * along - dx * side;
      if (world.ceiling(x, z, y - .15) < y + h || world.floor(x, z, y + .4)?.height > y - .2) return true;
    }
    return false;
  }
  function step(dt, input) {
    world.prepare(pos, pos.y < 100);
    move(dt, input);
    const steps = Math.max(1, Math.ceil(speed * dt / .5)), distance = speed * dt / steps;
    const dx = Math.sin(yaw), dz = Math.cos(yaw);
    let impact = 0;
    for (let i = 0; i < steps; i++) {
      const before = pos.y;
      const forward = Math.cos(path) * distance;
      pos.x += dx * forward;
      pos.z += dz * forward;
      pos.y = Math.min(1200, pos.y + Math.sin(path) * distance);
      const wheels = spec.wheels - spec.axle * Math.sin(pitch);
      const floor = world.floor(pos.x, pos.z, before + .3);
      above = pos.y - wheels - (floor?.height ?? 5);
      if (world.ceiling(pos.x, pos.z, before - .2) < pos.y + 1.12) return { crash: true };
      if (landed && (!floor || floor.wet || above > .95)) landed = false;
      if (above < -.85) return { crash: true };
      if (landed || above <= 0) {
        pos.y -= above;
        above = 0;
        if (!landed) {
          const sink = Math.max(0, -speed * Math.sin(path));
          if (sink > 7 || Math.abs(roll) > .35 || pitch < -.18) return { crash: true };
          if (!floor || floor.wet) {
            speed *= Math.exp(-dt / steps);
            path = Math.max(0, path);
            pitch = Math.max(0, pitch);
            if (speed < 18) return { crash: true };
          } else {
            if (gear < .99) return { crash: true };
            shake = impact = Math.min(1, .15 + sink * .12);
            stalled = false;
            warning = 0;
            if (sink > 3.2) path = Math.asin(sink * .38 / speed);
            else {
              landed = true;
              path = 0;
            }
          }
        }
      }
      if (blocked(dx, dz)) return { crash: true };
    }
    shake *= Math.exp(-7 * dt);
    place(dt, input.look, input.lift);
    return { impact, warning, rolling: landed ? Math.min(1, speed / 40) : 0 };
  }
  function place(dt, look, lift) {
    // High up the shadows are too coarse for a wing, and draw stripes on it.
    model.surface.receiveShadow = above < 250;
    plane.rotation.set(-pitch, yaw, -roll);
    model.animate(dt, { roll: stick * .38, pitch: pull * .4, rudder: -rudder * .45, flaps: -flap * .61, steer },
      gear, landed ? speed * dt : 0, landed && !speed ? 0 : .42 + throttle * .58);
    view += wrap(yaw - view) * (1 - Math.exp(-5 * dt));
    tilt = damp(tilt, path, 5, dt);
    const angle = view + look, rise = clamp(tilt * .78 - lift, -1.1, 1.1), far = spec.wing.at(-1)[0] * 2.6 + speed * .027;
    eye.set(pos.x - Math.sin(angle) * Math.cos(rise) * far, pos.y + far * (.23 - Math.sin(rise)), pos.z - Math.cos(angle) * Math.cos(rise) * far);
    aim.copy(pos).y += 1;
    if (shake > .01) eye.addScaledVector(new THREE.Vector3().randomDirection(), shake * .3);
    const ground = world.floor(eye.x, eye.z, pos.y + 1)?.height;
    if (ground !== undefined) eye.y = Math.max(eye.y, ground + .8);
    eye.copy(world.sweep(aim, eye, .7));
    camera.position.copy(eye);
    camera.up.set(0, 1, 0);
    camera.lookAt(aim.set(pos.x + Math.sin(angle) * far, pos.y + 1.4 + Math.sin(rise) * far, pos.z + Math.cos(angle) * far));
    camera.rotateZ(roll * .28);
    camera.fov = damp(camera.fov, 51 + Math.min(15, speed * .14), 3, dt);
  }
  function status() {
    const state = landed ? (speed ? 'Rolling' : 'Parked') : stalled ? 'STALL' : warning > .1 ? 'Stall warning' : returning ? 'Turning back' : '';
    const wheels = spec.fixed ? 'fixed' : gear === 1 ? 'down' : gear === 0 ? 'up' : down ? 'lowering' : 'raising';
    const vertical = landed ? '' : ' · ' + Math.round(speed * Math.sin(path) * 10) / 10 + ' m/s';
    return Math.round(speed * 1.944) + ' kt · ' + Math.round(above) + ' m' + vertical + ' · Throttle ' + Math.round(throttle * 100) +
      '% · Flaps ' + [0, 15, 30][setting] + '° · Gear ' + wheels + (state ? ' · ' + state : '');
  }
  return { plane, pos, begin, launch, step, command, status, blocks, board() { menu.selectedIndex = aircraft.indexOf(spec); },
    get yaw() { return yaw; }, get above() { return above; },
    get speed() { return speed; }, get landed() { return landed; }, get spec() { return spec; } };
}
