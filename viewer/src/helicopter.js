import * as THREE from 'three';
import { buildHelicopter, MAST, ROTOR, SKID, SKID_FRONT, SKID_REAR } from './helicopter-shape.js';
import { setupBoom, setupLook } from './pad.js';
import { setupRotorSound } from './rotor-sound.js';
import { linear } from './materials.js';
import { glowTexture } from './vehicles.js';

const { clamp, damp, lerp, smoothstep } = THREE.MathUtils;
const FAST = 67, CLIMB = 6.5, SINK = 5, GRAVITY = 9.81, DISC = ROTOR * Math.SQRT1_2;
const FOLLOW = 16, FOLLOW_ANGLE = .19;
// Where the skids touch the ground, sideways and along.
const FEET = [[-SKID, SKID_FRONT], [SKID, SKID_FRONT], [-SKID, SKID_REAR], [SKID, SKID_REAR]];
// Keep the Rescue ID for older viewers in the same room.
export const helicopter = { name: 'Air Ambulance', id: 6, width: SKID, fixed: true, vertical: true };

// The flight assist tilts the rotor to reach the speed the pilot asks for.
export function setupHelicopter({ world, camera, area, highest, shaded, muted }) {
  const plane = new THREE.Group(), pos = plane.position, velocity = new THREE.Vector3();
  const look = setupLook(-1.35, .8), boom = setupBoom(world), sound = setupRotorSound(), eye = new THREE.Vector3(), aim = new THREE.Vector3();
  let start, yaw = 0, view = 0, turning = 0, pitch = 0, roll = 0, spin = 0, load = 0, landed = false, above = 0, ground = 5, idle = 0, shake = 0, note = '', time = 0;
  let diskPitch = 0, diskRoll = 0, lift = 0, holdHeight;
  let landingView = false, landing = 0;
  let model;
  // A soft shadow straight below shows where it comes down.
  const mark = new THREE.Mesh(new THREE.CircleGeometry(1, 32).rotateX(-Math.PI / 2), new THREE.MeshBasicMaterial({
    color: 0, transparent: true, depthWrite: false, polygonOffset: true, polygonOffsetFactor: -4, polygonOffsetUnits: -40,
    blending: THREE.CustomBlending, blendEquationAlpha: THREE.MaxEquation }));
  const guides = new THREE.Group(), stripe = new THREE.PlaneGeometry(.075, SKID_FRONT - SKID_REAR).rotateX(-Math.PI / 2);
  const guide = new THREE.MeshBasicMaterial({ color: linear(0xf5ba50), polygonOffset: true, polygonOffsetFactor: -5, polygonOffsetUnits: -45 });
  for (const [x] of FEET.slice(0, 2)) {
    const skid = new THREE.Mesh(stripe, guide);
    skid.position.set(x, .025, (SKID_FRONT + SKID_REAR) / 2);
    guides.add(skid);
  }
  mark.add(guides);
  // Dust that the rotor blows away over the ground, and spray over the water.
  const puff = glowTexture('#ffffffff', '#ffffff00'), dust = Array.from({ length: 28 }, () => {
    const sprite = new THREE.Sprite(new THREE.SpriteMaterial({ map: puff, transparent: true, depthWrite: false }));
    sprite.visible = false;
    mark.add(sprite);
    return sprite;
  });
  const DUST = linear(0xa39c8c), SPRAY = linear(0xdfe6e8);
  let next = 0, nextPuff = 0, wet = false;

  function set(x, y, z, angle) {
    if (!model) {
      model = buildHelicopter();
      plane.add(model.craft);
    }
    pos.set(x, y, z);
    yaw = view = angle;
    velocity.set(0, 0, 0);
    turning = pitch = roll = diskPitch = diskRoll = lift = load = shake = idle = 0;
    holdHeight = undefined;
    note = '';
    wet = false;
    landingView = false;
    landing = 0;
    for (const sprite of dust) sprite.visible = false;
    look.reset();
    world.prepare(pos, true);
  }
  // Stand on the ground, ready to go.
  function stand(x, y, z, angle) {
    set(x, y, z, angle);
    start = [x, y, z, angle];
    landed = true;
    above = 0;
    ground = y;
    spin = .6;
    place(0);
  }
  function hover(x, y, z, angle) {
    set(x, y, z, angle);
    landed = false;
    spin = 1;
    ground = world.floor(x, z, y)?.height ?? 5;
    above = y - ground;
    lift = GRAVITY / efficiency(0);
    place(0);
  }
  // Find level ground with room for the rotor between walls, lamps and trees near a point, nearest first. Without any, hover above what is there.
  function launch(x, z, angle, y = 5) {
    world.prepare(aim.set(x, y, z), true);
    // Better with no tree in the way of the camera either.
    for (const clearView of [true, false]) for (let r = 0; r <= 75; r += 1.5) for (let i = 0, count = Math.max(1, Math.round(2.5 * r)); i < count; i++) {
      const a = angle + 2 * Math.PI * i / count, spot = free(x + r * Math.sin(a), z + r * Math.cos(a), y, angle, clearView);
      if (spot !== undefined) return stand(x + r * Math.sin(a), spot, z + r * Math.cos(a), angle);
    }
    again(x, z, angle);
  }
  function free(x, z, y, angle, clearView) {
    const floor = world.floor(x, z, y + 5), low = floor?.height;
    if (floor?.wet !== false || Math.abs(low - y) > 12 || shaded(x, z, ROTOR + .3)) return;
    const behind = angle + FOLLOW_ANGLE;
    if (clearView && shaded(x - FOLLOW * Math.sin(behind), z - FOLLOW * Math.cos(behind), 4)) return;
    for (let i = 0; i < 8; i++) for (const far of [2, ROTOR]) {
      const u = x + far * Math.sin(i * Math.PI / 4), v = z + far * Math.cos(i * Math.PI / 4), edge = world.floor(u, v, low + 2);
      if (edge?.wet !== false || Math.abs(edge.height - low) > (far > 2 ? 1 : .35) || world.ceiling(u, v, low + 1) < low + 12) return;
    }
    if (world.pushOut(x - 1.4 * Math.sin(angle), z - 1.4 * Math.cos(angle), angle, ROTOR + .5, ROTOR + 1, low + .3, low + 3.85).hits.length) return;
    // Not inside a building.
    if (world.lowest({ x, y: low + .5, z }) < low + 3) return low;
  }
  // Hover above everything near a point.
  function again(x, z, angle) {
    const box = new THREE.Box3().setFromCenterAndSize(aim.set(x, 0, z), new THREE.Vector3(30, 4000, 30));
    hover(x, Math.max(30, highest(box) + 12), z, angle);
  }
  function crash() {
    again(clamp(pos.x, area.west + 20, area.east - 20), clamp(pos.z, area.north + 20, area.south - 20), yaw);
  }
  // Whether the parked helicopter stands in the way of a person.
  function blocks(x, z) {
    const left = (x - pos.x) * Math.cos(yaw) - (z - pos.z) * Math.sin(yaw), along = (x - pos.x) * Math.sin(yaw) + (z - pos.z) * Math.cos(yaw);
    return Math.abs(left) < (along > -2.5 ? 1.22 : .42) && along > -7.2 && along < 2.95;
  }

  // A slope or a step under the skids. Nothing if they do not all stand on dry ground.
  function footing() {
    const sin = Math.sin(yaw), cos = Math.cos(yaw), list = FEET.map(([a, b]) => world.floor(pos.x + a * cos + b * sin, pos.z - a * sin + b * cos, pos.y + .8));
    if (list.some(floor => floor?.wet !== false)) return;
    const [a, b, c, d] = list.map(floor => floor.height), high = Math.max(a, b, c, d);
    if (high - Math.min(a, b, c, d) > .75) return;
    return { height: (a + b + c + d) / 4, pitch: Math.atan((c + d - a - b) / (2 * (SKID_FRONT - SKID_REAR))),
      roll: Math.atan((a + c - b - d) / (4 * SKID)) };
  }
  function efficiency(speed) {
    const groundEffect = .085 * (1 - smoothstep(above, 0, ROTOR * 1.5)) * (1 - smoothstep(speed, 3, 14));
    return 1 + groundEffect + .115 * smoothstep(speed, 6, 14);
  }
  function part(dt, { turn, climb, rudder, power, precision }) {
    const used = Math.max(Math.abs(turn), Math.abs(climb), Math.abs(rudder), Math.abs(power)) > .05;
    idle = used ? 0 : idle + dt;
    // On the ground the rotor turns slower, and stops after a while.
    spin += clamp((landed && power < .05 ? idle > 12 ? 0 : .68 : 1) - spin, -.16 * dt, .45 * dt);
    if (landed) {
      const ready = spin >= .91, raising = power > .05 && ready;
      lift = damp(lift, raising ? (GRAVITY + .8 + power) / efficiency(0) : 0, 4, dt);
      load = damp(load, .24 + .62 * lift / GRAVITY, 3, dt);
      turning = 0;
      if (!raising || lift * efficiency(0) <= GRAVITY + .12) return 0;
      landed = false;
    }
    const speed = Math.hypot(velocity.x, velocity.z);
    const cruise = precision ? 0 : smoothstep(speed, 10, 31);
    const turnLimit = Math.min(1.24, 6.6 / Math.max(speed, 4));
    turning = damp(turning, clamp(rudder + .8 * turn * cruise, -1, 1) * turnLimit, 3.3, dt);
    yaw += turning * dt;
    const sin = Math.sin(yaw), cos = Math.cos(yaw);
    const ahead = velocity.x * sin + velocity.z * cos, left = velocity.x * cos - velocity.z * sin;
    const dragAhead = .00063 * ahead * Math.abs(ahead), dragLeft = .014 * left * Math.abs(left);
    const targetAhead = -climb * (climb < 0 ? FAST : 12);
    const targetLeft = turn * (precision ? 4.5 : 8 * (1 - cruise));
    const push = clamp((targetAhead - ahead) * .86 + dragAhead, -4.8, 4.1);
    const slide = clamp((targetLeft - left) * 1.4 + dragLeft + turning * ahead, -5.8, 5.8);
    diskPitch = damp(diskPitch, Math.atan2(push, GRAVITY), 3.6, dt);
    diskRoll = damp(diskRoll, Math.atan2(slide, GRAVITY), 3.6, dt);
    pitch = damp(pitch, diskPitch * .72, 2.7, dt);
    roll = damp(roll, diskRoll * .88, 2.7, dt);

    // Translate collective input into a climb rate. Fade through a low hover in both directions.
    const powered = Math.abs(power) > .035;
    if (powered) holdHeight = undefined;
    else holdHeight ??= pos.y + velocity.y * .43;
    const low = Math.max(0, above), clear = smoothstep(low, .45, 2.8);
    const climbRate = lerp(.74, CLIMB, clear);
    const settle = lerp(.42, 1.25, smoothstep(low, .6, 2.8));
    const approach = lerp(settle, SINK, smoothstep(low, 3.1, 19));
    // With descent held, slow and level off before allowing the last metre of descent.
    const landingHeight = wet || speed > 2.4 || Math.abs(roll) > .14 || Math.abs(pitch) > .14 ? 1.05 : 0;
    const sinkRate = Math.min(approach, (low - landingHeight) * (landingHeight ? .9 : 1.7) + (landingHeight ? 0 : .19));
    const rise = !powered ? clamp((holdHeight - pos.y) * 1.15, -1.2, 1.2) : (power > 0 ? climbRate : sinkRate) * power;
    const rotorUp = Math.cos(diskPitch) * Math.cos(diskRoll), relativeLift = efficiency(speed);
    const dragUp = .043 * velocity.y * Math.abs(velocity.y);
    const wantedLift = (GRAVITY + dragUp + clamp((rise - velocity.y) * 2.3, -4.5, 4.4)) / (rotorUp * relativeLift);
    lift = damp(lift, Math.min(wantedLift, 1.5 * GRAVITY) * spin ** 2, 5.5, dt);
    const thrust = lift * relativeLift;
    const forward = thrust * Math.sin(diskPitch) * Math.cos(diskRoll) - dragAhead;
    const across = thrust * Math.sin(diskRoll) - dragLeft;
    velocity.x += (forward * sin + across * cos) * dt;
    velocity.z += (forward * cos - across * sin) * dt;
    velocity.y += (thrust * rotorUp - GRAVITY - dragUp) * dt;
    if (pos.y > 1100) velocity.y = Math.min(velocity.y, (1150 - pos.y) * .3);
    // The map ends. Stop there.
    note = '';
    for (const [axis, low, high] of [['x', area.west, area.east], ['z', area.north, area.south]]) {
      const room = velocity[axis] < 0 ? pos[axis] - low : high - pos[axis];
      if (room > 250) continue;
      note = 'The map ends here';
      velocity[axis] = Math.sign(velocity[axis]) * Math.min(Math.abs(velocity[axis]), Math.max(0, room * .4));
    }
    load = damp(load, clamp(.58 + (lift / GRAVITY - 1) * 1.6 + .17 * (speed / FAST) ** 2, 0, 1), 4, dt);
    return move(dt);
  }
  // Go in short steps. A wall pushes it back softly, and only a hard hit ends the flight.
  function move(dt) {
    const steps = Math.max(1, Math.ceil(velocity.length() * dt / .4));
    const reach = ROTOR * Math.hypot(Math.sin(diskPitch), Math.sin(diskRoll));
    const rotorLow = MAST - .15 - reach, rotorHigh = MAST + .15 + reach;
    let impact = 0;
    for (let i = 0; i < steps; i++) {
      const { x, y, z } = pos;
      pos.addScaledVector(velocity, dt / steps);
      // Two crossed squares approximate the rotor disc. The cabin and tail have separate bounds.
      const sin = Math.sin(yaw), cos = Math.cos(yaw);
      const parts = [[DISC, DISC, 0, 0, rotorLow, rotorHigh], [DISC, DISC, 0, Math.PI / 4, rotorLow, rotorHigh],
        [SKID, 2.67, .22, 0, .04, MAST], [1.38, 2.51, -4.68, 0, .96, 3.65]];
      for (const [wide, long, back, angle, low, high] of parts) {
        const u = pos.x + back * sin, v = pos.z + back * cos, touch = world.pushOut(u, v, yaw + angle, wide, long, pos.y + low, pos.y + high, false);
        if (!touch.hits.length) continue;
        for (const { nx, nz } of touch.hits) {
          const closing = -(velocity.x * nx + velocity.z * nz);
          if (closing <= 0) continue;
          impact = Math.max(impact, closing);
          velocity.x += 1.3 * closing * nx;
          velocity.z += 1.3 * closing * nz;
        }
        if (touch.free) {
          pos.x += touch.x - u;
          pos.z += touch.z - v;
        } else {
          pos.x = x;
          pos.z = z;
        }
      }
      if (impact > 13) return -1;
      const roof = Math.min(...[[0, 0], [DISC, 0], [-DISC, 0], [0, DISC], [0, -DISC]].map(([a, b]) => world.ceiling(pos.x + a, pos.z + b, y + 1.6) ?? Infinity));
      if (roof < pos.y + rotorHigh + .15) {
        impact = Math.max(impact, velocity.y);
        pos.y = Math.min(y, pos.y);
        velocity.y = Math.min(0, velocity.y);
        // A roof that comes lower from the side is a wall.
        if (roof < pos.y + rotorHigh) {
          pos.x = x;
          pos.z = z;
          velocity.x *= -.3;
          velocity.z *= -.3;
        }
      }
      const floor = world.floor(pos.x, pos.z, pos.y + 1);
      if (floor) ground = floor.height;
      wet = Boolean(floor?.wet);
      above = pos.y - ground;
      const feet = above < 1.2 ? footing() : undefined;
      if (feet) above = pos.y - feet.height;
      if (above > (wet ? .7 : 0)) continue;
      const fast = Math.hypot(velocity.x, velocity.z);
      if (-velocity.y > 9 || fast > 26) return -1;
      pos.y = (feet?.height ?? ground) + (wet ? .7 : 0);
      above = pos.y - ground;
      if (velocity.y < -2) impact = Math.max(impact, -velocity.y);
      velocity.y = Math.max(0, velocity.y);
      if (!feet) {
        note = wet ? 'Too low over the water' : 'Too uneven to land';
        continue;
      }
      // Slide to a stop on the skids.
      const drag = Math.exp(-4 * dt / steps);
      velocity.x *= drag;
      velocity.z *= drag;
      if (fast > 1.5) continue;
      landed = true;
      above = idle = 0;
      velocity.set(0, 0, 0);
      diskPitch = diskRoll = lift = 0;
      holdHeight = undefined;
      ({ pitch, roll } = feet);
      break;
    }
    if (impact > 1) shake = Math.max(shake, Math.min(1, impact * .08));
    return impact > 1 ? Math.min(1, impact * .1) : 0;
  }
  function step(dt, input, pad) {
    world.prepare(pos, above < 120);
    const parts = Math.max(1, Math.round(dt * 90));
    let impact = 0;
    for (let i = 0; i < parts; i++) {
      const hit = part(dt / parts, input);
      if (hit < 0) return { crash: true };
      impact = Math.max(impact, hit);
    }
    shake *= Math.exp(-7 * dt);
    look.follow(dt, pad);
    place(dt);
    return { impact, warning: 0, rolling: 0 };
  }
  // The rotor of an empty helicopter runs down. Return whether anything still moves.
  function rest(dt) {
    if (!spin) return false;
    spin = Math.max(0, spin - .16 * dt);
    model.animate(dt, spin, -pitch, -roll);
    blow(dt);
    hear();
    if (!spin) sound.hush();
    return true;
  }
  function hear() {
    if (muted() || document.hidden) sound.hush();
    else sound.play(spin, load, velocity.length(), camera.position.distanceTo(pos));
  }
  function blow(dt) {
    const strong = spin > .8 && above < 7 ? 1 - above / 7 : 0;
    next -= dt * strong;
    if (strong && next < 0) {
      next = .045;
      const sprite = dust[nextPuff++ % dust.length], a = Math.random() * 2 * Math.PI, way = sprite.userData;
      Object.assign(way, { life: 1, x: Math.sin(a), z: Math.cos(a), low: ground, far: 2 + 2 * Math.random(), size: 1 + Math.random(), thick: (wet ? .3 : .16) * strong });
      way.at = [pos.x, pos.z];
      sprite.material.color.copy(wet ? SPRAY : DUST);
      sprite.visible = true;
    }
    for (const sprite of dust) {
      const way = sprite.userData;
      if (!sprite.visible) continue;
      way.life -= dt * .9;
      sprite.visible = way.life > 0;
      const age = 1 - way.life, out = way.far + 9 * age * (1.6 - .6 * age);
      sprite.position.set(way.at[0] + way.x * out - mark.position.x, way.low + .3 + .9 * age - mark.position.y, way.at[1] + way.z * out - mark.position.z).divide(mark.scale);
      sprite.scale.setScalar(way.size * (1 + 2.4 * age)).divide(mark.scale);
      sprite.material.opacity = way.thick * way.life * Math.min(1, age * 8);
    }
  }
  function place(dt) {
    time += dt;
    // In the air it is never quite still.
    const sway = landed ? 0 : .006 * (1 - smoothstep(velocity.length(), 2, 12));
    plane.rotation.set(pitch + sway * Math.sin(time * 1.3), yaw, -roll + sway * Math.sin(time * 1.7), 'YXZ');
    model.animate(dt, spin, diskPitch - pitch, diskRoll - roll);
    hear();
    view = dt ? view + Math.atan2(Math.sin(yaw - view), Math.cos(yaw - view)) * (1 - Math.exp(-4 * dt)) : yaw;
    // Behind and above. Looking down, the camera climbs over the helicopter and holds it in the upper part of the picture.
    const speed = Math.hypot(velocity.x, velocity.z), tilt = look.behind ? 0 : look.pitch;
    landing = damp(landing, Number(landingView && !look.behind), 5, dt);
    const angle = view + (look.behind ? Math.PI : (look.yaw + FOLLOW_ANGLE) * (1 - landing));
    const far = (FOLLOW + speed * .09) * look.zoom * lerp(1, .77, landing);
    const chaseHeight = clamp(.3 - tilt, -.12, 1.12);
    const height = lerp(chaseHeight, 1.12, landing);
    const down = lerp(Math.min(1.5, chaseHeight - .16 + .5 * Math.max(0, -tilt - .4) - Math.max(0, tilt - .42)), 1.34, landing);
    eye.set(pos.x - Math.sin(angle) * Math.cos(height) * far, pos.y + 1.6 + Math.sin(height) * far, pos.z - Math.cos(angle) * Math.cos(height) * far);
    if (shake > .01) eye.addScaledVector(new THREE.Vector3().randomDirection(), shake * .3);
    const low = above < 60 ? world.floor(eye.x, eye.z, pos.y + 3)?.height : undefined;
    if (low !== undefined) eye.y = Math.max(eye.y, low + .7);
    camera.position.copy(boom(aim.set(pos.x, pos.y + 2, pos.z), eye, .5, dt));
    camera.lookAt(aim.set(Math.sin(angle) * Math.cos(down), -Math.sin(down), Math.cos(angle) * Math.cos(down)).add(camera.position));
    camera.fov = damp(camera.fov, 52 + Math.min(12, speed * .2), 3, dt);
    const below = !landed && above < 90;
    mark.position.set(pos.x, ground + .08, pos.z);
    mark.scale.setScalar(ROTOR * (.6 + above * .006));
    mark.material.opacity = below && !wet ? .42 * (1 - above / 90) : 0;
    const spot = landing > .5 && below && above < 35 && !wet ? footing() : undefined;
    guides.visible = Boolean(spot);
    if (spot) {
      guides.rotation.set(spot.pitch, yaw, -spot.roll, 'YXZ');
      guides.position.y = (spot.height - ground) / mark.scale.x;
    }
    guides.scale.setScalar(1 / mark.scale.x);
    blow(dt);
  }
  function figures() {
    const speed = Math.hypot(velocity.x, velocity.z);
    if (landed) return { speed: 0, height: 0, hint: spin < .5 ? 'Engine off' : lift > .5 ? 'Light on the skids' : '' };
    return { speed, height: Math.max(0, above), climb: velocity.y > .5 ? 1 : velocity.y < -.5 ? -1 : 0,
      hint: landingView ? 'Landing view' : !note && speed < .5 && Math.abs(velocity.y) < .3 ? 'Hovering' : '', warning: note };
  }
  document.addEventListener('visibilitychange', () => { if (document.hidden) sound.hush(); });
  return { plane, mark, get model() { return model; }, pos, look, launch, step, rest, figures, blocks, hush: sound.hush,
    board() {}, spec: helicopter, kind: helicopter.name,
    command(name) {
      if (name !== 'landing') return;
      landingView = !landingView;
      return landingView ? 'Landing view' : 'Follow view';
    },
    // Take over from a plane in the air.
    take(...place) {
      start = undefined;
      hover(...place);
    },
    restart() {
      if (start) stand(...start);
      else again(pos.x, pos.z, yaw);
    },
    crash,
    get moving() { return spin > 0; }, get yaw() { return yaw; }, get above() { return above; }, get landed() { return landed; }, get speed() { return velocity.length(); } };
}
