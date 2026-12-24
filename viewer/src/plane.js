import * as THREE from 'three';
import { aircraft, buildAircraft } from './aircraft.js';
import { setupBoom, setupLook } from './pad.js';

const { clamp, damp, smoothstep } = THREE.MathUtils;
const gravity = 9.81;
// Lift that a wing gives before it stalls, and what full flaps add.
const LIFT = 1.44, FLAPS = .9;
const wrap = a => Math.atan2(Math.sin(a), Math.cos(a));

export function setupPlane({ world, scene, camera, width, height, menu }) {
  const models = aircraft.map(buildAircraft);
  const plane = new THREE.Group(), pos = plane.position, eye = new THREE.Vector3(), aim = new THREE.Vector3();
  const start = new THREE.Vector3(), look = setupLook(-1.1, .9), boom = setupBoom(world);
  let model, spec, heading, yaw, pitch, roll, speed, path, throttle, trim, landed, above, view, tilt, shake, warning, stalled;
  let stick, pull, rudder, gear, down, flap, setting, steer, returning, recovery, rolling, pitching, hold, approach, backing, time = 0;
  // A soft shadow straight below shows how high the plane is, whatever the sun does.
  const mark = new THREE.Mesh(new THREE.CircleGeometry(1, 32).rotateX(-Math.PI / 2), new THREE.MeshBasicMaterial({
    color: 0, transparent: true, depthWrite: false, polygonOffset: true, polygonOffsetFactor: -4, polygonOffsetUnits: -40,
    blending: THREE.CustomBlending, blendEquationAlpha: THREE.MaxEquation }));
  plane.rotation.order = 'YXZ';

  // Force per unit mass for a coefficient of one, and full thrust at this speed.
  const pressure = v => .6125 * spec.area * v * v / spec.mass;
  const thrust = v => spec.thrust / spec.mass * (2 - 1.5 * v / spec.max);
  function begin(x, y, z, angle) {
    spec = aircraft[menu.selectedIndex];
    model = models[menu.selectedIndex];
    plane.clear().add(model.plane);
    pos.set(x, y, z);
    yaw = view = angle;
    pitch = roll = path = shake = tilt = warning = stick = pull = rudder = steer = flap = rolling = pitching = 0;
    setting = undefined;
    down = Boolean(spec.fixed);
    gear = Number(down);
    speed = hold = spec.cruise;
    // A safe speed to land at, 30% above the stall with full flaps.
    approach = 1.3 * Math.sqrt(gravity / pressure(1) / (LIFT + FLAPS));
    trim = gravity / pressure(speed);
    throttle = pressure(speed) * (spec.drag + spec.induced * trim ** 2) / thrust(speed);
    landed = stalled = returning = recovery = backing = false;
    look.reset();
    world.prepare(pos, y < 100);
    above = y - (world.floor(x, z, y)?.height ?? 5) - spec.wheels;
    place(0);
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
    // The flaps set themselves until the pilot chooses. The fourth press hands them back.
    if (action === 'flaps') setting = setting === undefined ? 0 : setting < 2 ? setting + 1 : undefined;
    if (action === 'next') menu.selectedIndex = (menu.selectedIndex + 1) % aircraft.length;
    if (action === 'change' || action === 'next') launch(pos.x, pos.z, yaw);
    if (action === 'restart') launch(start.x, start.z, heading);
  }
  function move(dt, input) {
    const rate = input.keyboard ? 6 : 14, { power } = input;
    stick = damp(stick, input.turn, rate, dt);
    pull = damp(pull, input.climb, rate, dt);
    rudder = damp(rudder, input.rudder, 9, dt);
    // Let go of both and the engine holds the speed. On the ground it idles.
    if (Math.abs(power) > .05) hold = clamp(speed, approach, spec.cruise);
    const level = gravity / pressure(hold), needed = pressure(hold) * (spec.drag + spec.induced * level ** 2 +
      .085 * flap + (spec.fixed ? 0 : .032 * gear)) / thrust(hold);
    const idle = landed ? 0 : clamp(needed + .05 * (hold - speed), 0, .8);
    // Even with L2 held, a little power keeps the plane in the air at the speed for landing. Just above the ground it goes.
    const kept = landed ? 0 : .6 * needed * smoothstep(above, 3, 12) * (1 - smoothstep(speed, approach * .93, approach * 1.04));
    throttle = damp(throttle, power > 0 ? idle + (1 - idle) * power : Math.max(kept, idle * (1 + power)), power ? 3 : 1.5, dt);
    // Flaps and wheels come out by themselves on the way in.
    const wanted = setting !== undefined ? setting / 2 : landed ? (power > 0 ? .5 : flap)
      : 1 - smoothstep(speed, approach * 1.12, approach * 1.55);
    flap += clamp(wanted - flap, -dt * .4, dt * .4);
    if (!landed && above < 45 && path < -.01 && (power < 0 || speed < approach * 1.5)) down = true;
    gear += clamp(Number(down) - gear, -dt * .65, dt * .65);

    // Angle of attack is the difference between the nose and the flight path.
    const q = pressure(speed), limit = LIFT + FLAPS * flap;
    const stall = Math.sqrt(gravity / pressure(1) / limit);
    const cl = clamp(trim + 5.1 * (pitch - path) + FLAPS * flap, -.85, limit);
    // Close to the ground the air under the wing carries the plane, and it drags less.
    const cushion = 1 - smoothstep(above, 1, spec.wing.at(-1)[0] * 2.4);
    const drag = spec.drag + spec.induced * cl * cl * (1 - .55 * cushion) + .085 * flap + (spec.fixed ? 0 : .032 * gear);
    // L2 also opens the air brakes, down to the speed for landing.
    const brakes = .18 * Math.max(0, -power) * smoothstep(speed, approach, approach * 1.4);
    const accel = thrust(speed) * throttle - q * (drag + brakes) - gravity * Math.sin(path);
    if (landed) return taxi(dt, accel, power, q * cl > gravity, stall);
    steer = 0;
    // Ease off at high incidence. If the wing stalls, let the nose fall until airspeed returns.
    warning = Math.max(1 - smoothstep(speed / stall, 1, 1.2), smoothstep(cl / limit, .8, 1));
    if (cl >= limit || speed < stall) stalled = true;
    if (stalled && speed > stall * 1.16 && cl < limit * .72) {
      stalled = false;
      recovery = true;
    }
    let turnRate, climbRate;
    if (stalled) {
      climbRate = (Math.max(-.53, path - .08) - pitch) * 2.4;
      turnRate = -roll * 2.7;
    } else {
      if (recovery) {
        climbRate = -pitch * 1.4;
        if (Math.abs(pitch) < .02 || Math.abs(pull) > .1) recovery = false;
      } else if (Math.abs(pull) > .04) {
        const authority = pull > 0 ? 1 - .87 * smoothstep(cl / limit, .64, 1) : .72;
        climbRate = spec.pitch * pull * authority;
      } else {
        // Hands off, the plane goes back to level flight. Without power it sinks instead, and keeps a safe speed.
        const least = approach * (power < 0 ? 1.08 : .92);
        const goal = power > .5 && above < 40 && speed > stall * 1.15 ? .07 : clamp((speed - least) / least * 1.1, -.12, 0);
        const need = clamp((gravity * Math.cos(path) + (goal - path) * 1.2 * speed) / Math.cos(roll) / q, -.3, limit * .8);
        climbRate = clamp((path + (need - trim - FLAPS * flap) / 5.1 - pitch) * 3.6, -spec.pitch, spec.pitch);
      }
      turnRate = Math.abs(stick) > .04 ? spec.bank * stick : -roll * 1.35;
    }
    // Weight. The plane takes a moment to start and to stop rolling, and a heavy one takes longer.
    rolling = damp(rolling, turnRate, 6 * spec.bank ** .5, dt);
    pitching = damp(pitching, climbRate, 9 * (spec.pitch / .3) ** .5, dt);
    // The air shakes the wing before it lets go.
    time += dt;
    const buffet = warning * warning * .05;
    roll = clamp(roll + (rolling + buffet * 5 * Math.sin(time * 31)) * dt, -1.17, 1.17);
    pitch = clamp(pitch + (pitching + buffet * 4 * Math.sin(time * 43)) * dt, -.87, .78);
    if (warning > .3) shake = Math.max(shake, warning * .16);
    const lift = q * cl * (stalled ? .55 : 1);
    // Catch a sinking plane near the ground, as far as the air there can. A dive still goes through it.
    const sink = -speed * Math.sin(path), caught = Math.min(6, Math.max(0, sink - 1 - above * .4) * 2.2) *
      cushion * (1 - smoothstep(-pitch, .12, .3)) * smoothstep(speed, stall * .8, stall);
    speed = clamp(speed + accel * dt, stall * .62, spec.max);
    path = clamp(path + (lift * Math.cos(roll) + caught - gravity * Math.cos(path)) * dt / speed, -1.05, .8);
    yaw += (lift * Math.sin(roll) / speed + rudder * .28) * dt;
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
  // Roll on the wheels. L2 brakes, and after a stop a new press backs up.
  function taxi(dt, accel, power, lifting, stall) {
    const rest = spec.tailwheel ? .18 * (1 - smoothstep(speed, 5, 25)) : 0;
    if (power > -.05) backing = !speed;
    if (backing && power < -.05) speed = damp(speed, 2.2 * power, 1.5, dt);
    else {
      const slow = .6 + 7 * Math.max(0, -power);
      speed = speed < 0 ? Math.min(0, speed + 3 * dt) : Math.max(0, speed + (accel - slow) * dt);
    }
    steer = clamp(rudder + stick, -1, 1) * .9 / (1 + Math.abs(speed) * .16);
    yaw += steer * clamp(speed / Math.abs(spec.front - spec.axle), -2, 2) * dt;
    pitch = damp(pitch, rest + Math.max(0, pull) * .155 * smoothstep(speed, stall * .7, stall), 5, dt);
    roll = damp(roll, 0, 8, dt);
    warning = rolling = pitching = 0;
    if (lifting && power > 0 && speed > stall * 1.04 && (pull > .08 || speed > approach * 1.2)) {
      landed = false;
      path = .048;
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
      // On the ground a wing tip may brush a bank beside the road.
      const room = side && landed ? -.6 : .2;
      if (world.ceiling(x, z, y - .15) < y + h || world.floor(x, z, y + .8)?.height > y - room) return true;
    }
    return false;
  }
  function step(dt, input, pad) {
    world.prepare(pos, pos.y < 100);
    const turned = yaw;
    move(dt, input);
    const steps = Math.max(1, Math.ceil(Math.abs(speed) * dt / .5)), distance = speed * dt / steps;
    const dx = Math.sin(yaw), dz = Math.cos(yaw);
    let impact = 0;
    // Stand still again where the plane stood before.
    const halt = (x, y, z) => {
      pos.set(x, y, z);
      yaw = turned;
      shake = impact = Math.min(1, Math.abs(speed) * .1);
      speed = above = 0;
    };
    for (let i = 0; i < steps; i++) {
      const { x, y: before, z } = pos;
      const forward = Math.cos(path) * distance;
      pos.x += dx * forward;
      pos.z += dz * forward;
      pos.y = Math.min(1200, pos.y + Math.sin(path) * distance);
      const wheels = spec.wheels - spec.axle * Math.sin(pitch);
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
          const sink = Math.max(0, -speed * Math.sin(path));
          if (sink > 10 || Math.abs(roll) > .6 || pitch < -.35) return { crash: true };
          if (!floor || floor.wet) {
            speed *= Math.exp(-dt / steps);
            path = Math.max(0, path);
            pitch = Math.max(0, pitch);
            if (speed < 18) return { crash: true };
          } else {
            // Too fast for the wheels to come out in time. Skip off the ground, or crash.
            if (!down && sink > 3) return { crash: true };
            shake = impact = Math.min(1, .15 + sink * .1);
            stalled = false;
            warning = 0;
            if (!down) path = .03;
            else if (sink > 3) path = Math.asin(Math.min(2.4, sink * .32) / speed);
            else {
              landed = true;
              gear = 1;
              backing = false;
              path = 0;
            }
          }
        }
      }
      if (blocked(dx, dz)) {
        if (!slow) return { crash: true };
        halt(x, before, z);
        break;
      }
    }
    shake *= Math.exp(-7 * dt);
    look.follow(dt, pad);
    place(dt);
    return { impact, warning, rolling: landed ? Math.min(1, speed / 40) : 0 };
  }
  function place(dt) {
    plane.rotation.set(-pitch, yaw, -roll);
    model.animate(dt, { roll: stick * .38, pitch: pull * .4, rudder: -rudder * .45, flaps: -flap * .61, steer },
      gear, landed ? speed * dt : 0, landed && !speed && throttle < .02 ? 0 : .42 + throttle * .58);
    view += wrap(yaw - view) * (1 - Math.exp(-5 * dt));
    tilt = damp(tilt, path, 5, dt);
    const angle = view + (look.behind ? Math.PI : look.yaw), rise = clamp((look.behind ? -1 : Math.cos(look.yaw)) * tilt * .78 + (look.behind ? 0 : look.pitch), -1.1, 1.1),
      far = (spec.wing.at(-1)[0] * 2.6 + speed * .027) * look.zoom;
    eye.set(pos.x - Math.sin(angle) * Math.cos(rise) * far, pos.y + far * (.23 - Math.sin(rise)), pos.z - Math.cos(angle) * Math.cos(rise) * far);
    aim.copy(pos).y += 1;
    if (shake > .01) eye.addScaledVector(new THREE.Vector3().randomDirection(), shake * .3);
    const ground = world.floor(eye.x, eye.z, pos.y + 1)?.height;
    if (ground !== undefined) eye.y = Math.max(eye.y, ground + .8);
    camera.position.copy(boom(aim, eye, .7, dt));
    camera.up.set(0, 1, 0);
    camera.lookAt(aim.set(pos.x + Math.sin(angle) * far, pos.y + 1.4 + Math.sin(rise) * far, pos.z + Math.cos(angle) * far));
    camera.rotateZ(roll * .28);
    camera.fov = damp(camera.fov, 51 + Math.min(15, speed * .14), 3, dt);
    const below = !landed && above < 70 && plane.parent ? world.floor(pos.x, pos.z, pos.y)?.height : undefined;
    mark.visible = below !== undefined;
    if (!mark.visible) return;
    mark.position.set(pos.x, below + .08, pos.z);
    mark.scale.setScalar(spec.wing.at(-1)[0] * (.55 + above * .008));
    mark.material.opacity = .42 * (1 - above / 70);
  }
  function status() {
    const state = landed ? (speed ? 'Rolling' : 'Parked') : stalled ? 'STALL · push forward' : warning > .1 ? 'Slow · more speed' : returning ? 'Turning back' : '';
    const wheels = spec.fixed ? '' : ' · Wheels ' + (gear === 1 ? 'down' : gear === 0 ? 'up' : 'moving');
    const sink = landed ? 0 : speed * Math.sin(path);
    return Math.round(Math.abs(speed) * 1.944) + ' kt' + (landed ? '' : '   ' + Math.max(0, Math.round(above)) + ' m   ' +
      (sink < -.5 ? '▼ ' : sink > .5 ? '▲ ' : '') + Math.abs(sink).toFixed(1) + ' m/s') + (state ? '   ' + state : '') +
      '\nLand at about ' + Math.round(approach * 1.944) + ' kt · Engine ' + Math.round(throttle * 100) + '% · Flaps ' +
      Math.round(flap * 30) + '°' + (setting === undefined ? ' auto' : '') + wheels;
  }
  return { plane, mark, pos, look, begin, launch, step, command, status, blocks, board() { menu.selectedIndex = aircraft.indexOf(spec); },
    get yaw() { return yaw; }, get above() { return above; },
    get speed() { return speed; }, get landed() { return landed; }, get spec() { return spec; },
    get steep() { return !landed && above < 60 && speed * Math.sin(path) < -5; } };
}
