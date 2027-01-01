import * as THREE from 'three';
import { detail } from './detail.js';
import { createDriver } from './driver.js';
import { linear } from './materials.js';
import { gamepad, press, setupBoom, setupLook, squeeze, stick } from './pad.js';
import { openSound, resumeSound } from './sound.js';
import { vehicles, buildVehicle, glowTexture } from './vehicles.js';

export function setupDriving({ renderer, scene, camera, controls, redraw, groundMeshes, world, arrive, getOut, ui }) {
  const { near, prepare, height, pushOut } = world;
  const look = setupLook(-.95, .5), boom = setupBoom(world);
  const road = (x, z, y, limit) => height(x, z, y, limit, true);

  const models = vehicles.map(buildVehicle);
  let spec = vehicles[0], model = models[0];
  const driver = createDriver();
  function touching({ x, y, z }, angle, vehicle = spec) {
    return pushOut(x, z, angle, ...vehicle.body, y + .3, y + vehicle.height);
  }
  // Under a bridge or in a passage no wall is ahead. Check the deck overhead too.
  function headroom(x, z, y, vehicle) {
    return !(world.ceiling(x, z, y + 1) < y + vehicle.height);
  }
  function fits(p, angle, vehicle) {
    if (touching(p, angle, vehicle).hits.length || !headroom(p.x, p.z, p.y, vehicle)) return false;
    const dx = Math.sin(angle), dz = Math.cos(angle);
    for (const end of [-vehicle.nose, vehicle.nose]) for (const side of [-vehicle.edge, vehicle.edge]) {
      const x = p.x + dx * end + dz * side, z = p.z + dz * end - dx * side;
      if (height(x, z, p.y, 1.5) === undefined || !headroom(x, z, p.y, vehicle)) return false;
    }
    return true;
  }
  // Look for a straight run of road near the selected point. Prefer a heading
  // close to the current view when both directions are open. With along, that is the way of a street right there.
  function findStart(quiet, along) {
    const p = controls.target;
    prepare(p);
    const heading = Math.atan2(p.x - camera.position.x, p.z - camera.position.z);
    let best, score = -Infinity;
    for (let r = 0; r <= (along ? 10 : 60); r += 1.5) {
      const count = Math.max(1, Math.ceil(4 * r));
      for (let i = 0; i < count; i++) {
        const a = 2 * Math.PI * i / count;
        const x = p.x + r * Math.sin(a), z = p.z + r * Math.cos(a);
        const y = road(x, z, p.y, Infinity);
        if (y === undefined) continue;
        for (let j = 0; j < 32; j++) {
          const angle = heading + j * Math.PI / 16;
          const dx = Math.sin(angle), dz = Math.cos(angle);
          if ([-1, 1].some(k => road(x + k * dz * spec.body[0], z - k * dx * spec.body[0], y) === undefined)) continue;
          if (!fits({ x, y, z }, angle, spec)) continue;
          let distance = 0;
          for (const d of [-2, 2, 4, 7, 11, 16, 22]) {
            if (road(x + d * dx, z + d * dz, y, 1 + Math.abs(d) * .15) === undefined) break;
            distance = d;
          }
          const rank = distance + (along ? 30 : 3) * Math.cos(angle - heading) - r - 2 * Math.abs(y - p.y);
          if (distance >= 4 && rank > score) {
            best = { position: new THREE.Vector3(x, y, z), angle };
            score = rank;
          }
        }
      }
      if (best && r >= 6) break;
    }
    if (!best) {
      if (!quiet) ui.say('No road nearby');
      return;
    }
    // Refine the heading with both front tyres, so a long straight bridge
    // doesn't start with the car pointing a few degrees towards the kerb.
    const { x, y, z } = best.position;
    const coarse = best.angle;
    let run = 0;
    for (let j = -12; j <= 12; j++) {
      const angle = coarse + j * Math.PI / 180;
      if (!fits(best.position, angle, spec)) continue;
      const dx = Math.sin(angle), dz = Math.cos(angle);
      let h = y;
      for (let d = 1; d <= 60; d++) {
        const px = x + dx * d, pz = z + dz * d;
        h = road(px, pz, h);
        if (h === undefined || road(px + dz * spec.track, pz - dx * spec.track, h) === undefined ||
            road(px - dz * spec.track, pz + dx * spec.track, h) === undefined) break;
        if (d - Math.abs(j) * .05 > run) {
          run = d - Math.abs(j) * .05;
          best.angle = angle;
        }
      }
    }
    return best;
  }

  // Tyre smoke from the rear wheels while the car slides.
  const smoke = new THREE.Group();
  const puff = glowTexture('#ffffffff', '#ffffff00');
  const puffs = Array.from({ length: 64 }, () => {
    const sprite = new THREE.Sprite(new THREE.SpriteMaterial({ map: puff, color: linear(0xe6e4df), transparent: true, depthWrite: false }));
    sprite.visible = false;
    sprite.userData.life = 0;
    smoke.add(sprite);
    return sprite;
  });
  let nextPuff = 0, alive = 0;
  const wheelPoint = new THREE.Vector3();
  function emit(side) {
    const sprite = puffs[nextPuff++ % puffs.length];
    model.car.localToWorld(wheelPoint.set(spec.track * side, .15, spec.axles[0]));
    sprite.position.copy(wheelPoint);
    sprite.userData.life = 1.3;
    sprite.visible = true;
  }
  function updateSmoke(dt) {
    alive = 0;
    for (const sprite of puffs) {
      if (!sprite.visible) continue;
      sprite.userData.life -= dt;
      if (sprite.userData.life <= 0) {
        sprite.visible = false;
        continue;
      }
      alive++;
      const age = 1.3 - sprite.userData.life;
      sprite.scale.setScalar(.8 + age * 1.9);
      sprite.material.opacity = .28 * sprite.userData.life / 1.3;
      sprite.position.y += .6 * dt;
    }
  }

  let audio, muted = false;
  function startSound() {
    if (!audio) {
      const ctx = openSound();
      const mix = ctx.createDynamicsCompressor(), out = ctx.createGain();
      mix.threshold.value = -16;
      mix.knee.value = 10;
      mix.ratio.value = 8;
      out.gain.value = 0;
      const rumble = ctx.createBiquadFilter();
      rumble.type = 'highpass';
      rumble.frequency.value = 24;
      rumble.Q.value = -3;
      mix.connect(rumble).connect(out).connect(ctx.destination);

      // Two firings per revolution, with a weaker crank note between pulses.
      const engine = ctx.createOscillator(), tone = ctx.createBiquadFilter(), level = ctx.createGain();
      const harmonics = [0, .32, 1, .18, .65, .09, .42, .05, .25, 0, .14, 0, .08];
      engine.setPeriodicWave(ctx.createPeriodicWave(new Float32Array(harmonics.length), harmonics));
      engine.frequency.value = 14;
      tone.frequency.value = 180;
      tone.Q.value = -3;
      level.gain.value = .05;
      engine.connect(tone).connect(level).connect(mix);
      engine.start();

      const buffer = ctx.createBuffer(1, ctx.sampleRate * 4, ctx.sampleRate);
      const data = buffer.getChannelData(0);
      for (let i = 0; i < data.length; i++) data[i] = Math.random() * 2 - 1;
      const source = ctx.createBufferSource();
      source.buffer = buffer;
      source.loop = true;
      source.start();
      function noise(type, frequency, Q, destination = mix) {
        const filter = ctx.createBiquadFilter(), gain = ctx.createGain();
        filter.type = type;
        filter.frequency.value = frequency;
        filter.Q.value = Q;
        gain.gain.value = 0;
        source.connect(filter).connect(gain).connect(destination);
        return { level: gain.gain, pitch: filter.frequency };
      }
      // Vary pulse strength and timing slightly to break up the steady engine note.
      noise('lowpass', 75, 0, level.gain).level.value = .45;
      noise('lowpass', 12, 0, engine.detune).level.value = 550;
      audio = { ctx, out: out.gain, rpm: engine.frequency, tone: tone.frequency, level: level.gain,
        squeal: noise('bandpass', 1100, 16),
        bump: noise('lowpass', 150, 2) };
    }
    resumeSound(audio.ctx);
    audio.out.setTargetAtTime(muted || document.hidden ? 0 : .65, audio.ctx.currentTime, .06);
  }
  function updateSound(forward, side, power, handbrake, bump) {
    const t = audio.ctx.currentTime, speed = Math.abs(forward);
    // Leave room between upshifts and downshifts so cruising holds a gear.
    const { gears, idle, revs, tone } = spec;
    const gear = audio.gear;
    while (audio.gear < gears.length - 1 && speed > gears[audio.gear]) audio.gear++;
    while (audio.gear && speed < gears[audio.gear - 1] * .72) audio.gear--;
    if (gear !== audio.gear) audio.shift = t + .14;
    const load = power && t >= audio.shift ? 1 : 0;
    const rpm = Math.max(idle + load * 650, revs * speed / gears[audio.gear]);
    audio.rpm.setTargetAtTime(rpm / 60, t, .09);
    audio.tone.setTargetAtTime(105 + rpm * .08 + load * tone, t, .08);
    audio.level.setTargetAtTime(.05 + speed * .003 + load * .16, t, .06);
    const slide = Math.min(1, Math.max(0, (Math.abs(side) - (handbrake ? .7 : 2)) / 5));
    audio.squeal.pitch.setTargetAtTime(880 + slide * 420 + speed * 9, t, .06);
    audio.squeal.level.setTargetAtTime(.7 * slide, t, .04);
    if (bump && t >= audio.nextBump) {
      audio.nextBump = t + .1;
      audio.bump.pitch.setTargetAtTime(blocked ? 105 : 205, t, .005);
      audio.bump.level.setTargetAtTime(bump * (blocked ? 5 : 1.5), t, .003);
      audio.bump.level.setTargetAtTime(0, t + .012, blocked ? .075 : .035);
    }
  }
  function stopSound() {
    audio?.out.setTargetAtTime(0, audio.ctx.currentTime, .025);
  }

  // Read the keyboard and the first connected gamepad. The left stick steers, R2 accelerates,
  // L2 brakes and then reverses, and R1 is the handbrake.
  const keys = new Set();
  const held = (...codes) => codes.some(code => keys.has(code));
  function read(pad) {
    let throttle = Number(held('KeyW', 'ArrowUp')), brake = Number(held('KeyS', 'ArrowDown'));
    let turn = Number(held('KeyA', 'ArrowLeft')) - Number(held('KeyD', 'ArrowRight'));
    throttle = Math.max(throttle, squeeze(pad, 7));
    brake = Math.max(brake, squeeze(pad, 6));
    const { x } = stick(pad, 0, .08, 1.6);
    if (Math.abs(x) > Math.abs(turn)) turn = -x;
    return { throttle, brake, turn, handbrake: held('Space') || press(pad, 5) };
  }
  let previous = [], nextRumble = 0;
  function buttons(pad) {
    pad.buttons.forEach((button, i) => {
      if (button.pressed && !previous[i]) command({ 3: 'out', 8: 'camera', 12: 'restart', 14: 'last', 15: 'next', 17: 'camera' }[i]);
    });
    previous = pad.buttons.map(button => button.pressed);
  }
  function rumble(strong, weak, duration) {
    const now = performance.now();
    if (now < nextRumble) return;
    nextRumble = now + duration * .8;
    gamepad()?.vibrationActuator?.playEffect?.('dual-rumble', { duration, strongMagnitude: strong, weakMagnitude: weak })
      .catch(() => {});
  }
  function command(name) {
    if (name === 'out') getOut();
    else if (name === 'restart') reset();
    else if (name === 'next') step(1);
    else if (name === 'last') step(-1);
    else if (name === 'camera') look.next();
  }
  function step(by) {
    change(vehicles[(vehicles.indexOf(spec) + by + vehicles.length) % vehicles.length]);
    ui.flash();
  }

  // Where the car is. What you see rides a little behind it in height and pitch, to soften kerbs.
  const pos = new THREE.Vector3();
  const velocity = new THREE.Vector2(), turned = new THREE.Vector2(), zero = new THREE.Vector2();
  const eye = new THREE.Vector3(), aim = new THREE.Vector3(), before = new THREE.Vector3();
  let active = false, quiet = false;
  let start, frame, last, yaw, yawRate, view, distance, steer, drift, forward, shake, blocked, puffTime = 0, resting = 0, level = 0, pitch = 0;
  function change(next) {
    if (active) {
      prepare(pos);
      if (!fits(pos, yaw, next)) {
        ui.say(next.name + ' does not fit here');
        return;
      }
      scene.remove(model.car);
      if (!fits(start.position, start.angle, next)) start = { position: pos.clone(), angle: yaw };
    }
    spec = next;
    model = models[vehicles.indexOf(spec)];
    if (!active) return;
    model.cabin.add(driver.person);
    scene.add(model.car);
    velocity.clampLength(0, spec.speed);
    forward = velocity.x * Math.sin(yaw) + velocity.y * Math.cos(yaw);
    yawRate = drift = shake = 0;
    audio.gear = 0;
    updateSound(forward, 0, false, false, 0);
    follow(1, gamepad());
  }

  function follow(dt, pad) {
    const x = Math.sin(yaw), z = Math.cos(yaw);
    const [rear, nose] = spec.axles;
    const front = height(pos.x + x * nose, pos.z + z * nose, pos.y) ?? pos.y;
    const back = height(pos.x + x * rear, pos.z + z * rear, pos.y) ?? pos.y;
    const soften = 1 - Math.exp(-14 * dt);
    level += (pos.y - level) * soften;
    pitch += (-Math.atan2(front - back, nose - rear) - pitch) * soften;
    const { car, body } = model;
    body.rotation.z = THREE.MathUtils.damp(body.rotation.z, THREE.MathUtils.clamp(yawRate * forward * spec.lean, -.06, .06), 5, dt);
    car.position.set(pos.x, level, pos.z);
    car.rotation.set(pitch, yaw, 0, 'YXZ');
    controls.target.copy(pos);
    // Let the camera trail the car's heading, so a slide or spin stays readable. Pull back and widen
    // the view with speed, and shake it on impacts.
    const speed = Math.abs(forward);
    look.behind = press(pad, 11) || held('KeyC');
    look.follow(dt, pad);
    view += Math.atan2(Math.sin(yaw - view), Math.cos(yaw - view)) * (1 - Math.exp(-4 * dt));
    const angle = view + (look.behind ? Math.PI : look.yaw), tilt = look.behind ? 0 : look.pitch;
    camera.fov += (40 + Math.min(22, speed * .55) - camera.fov) * (1 - Math.exp(-3 * dt));
    const reach = (spec.distance + speed * .15) * look.zoom;
    distance = dt ? THREE.MathUtils.damp(distance, reach, 5, dt) : reach;
    const high = (spec.eye + speed * .012) * look.zoom, rise = Math.atan2(high, distance) - tilt, far = Math.hypot(high, distance);
    eye.set(pos.x - Math.sin(angle) * Math.cos(rise) * far, level + Math.max(.6, Math.sin(rise) * far),
      pos.z - Math.cos(angle) * Math.cos(rise) * far);
    before.copy(camera.position);
    if (shake > .01) {
      eye.x += (Math.random() - .5) * shake * .4;
      eye.y += (Math.random() - .5) * shake * .4;
      shake *= Math.exp(-10 * dt);
    }
    // Keep a high chase camera below a bridge or the roof of a covered road.
    const roof = world.ceiling(eye.x, eye.z, pos.y + 1.5);
    if (roof < eye.y + .6) eye.y = roof - .6;
    // Pull the camera in towards the car where a wall is in the way, and keep it above the ground.
    camera.position.copy(boom(aim.set(pos.x, pos.y + 1.1, pos.z), eye, .4, dt));
    const ground = height(camera.position.x, camera.position.z, pos.y, 4);
    if (ground !== undefined) camera.position.y = Math.max(camera.position.y, ground + .6);
    resting = before.distanceToSquared(camera.position);
    camera.lookAt(aim.set(pos.x + Math.sin(angle) * spec.ahead, level + spec.aim + Math.max(0, tilt) * far, pos.z + Math.cos(angle) * spec.ahead));
    ui.show({ speed, hint: forward < -.3 ? 'Reverse' : '' }, [['r2', 'W', 'Go'], ['l2', 'S', 'Brake'], ['Left stick', 'A D', 'Steer'],
      ['y', 'F', 'Get out'], ['menu', 'Esc', 'Menu'], ['▼', '1 2 3 4', 'Walk · Cycle · Drive · Fly'], ['r1', 'Space', 'Handbrake'], ['◀ ▶', 'Q E', spec.name],
      ['view', 'V', 'Camera']]);
    redraw();
  }
  function reset() {
    pos.copy(start.position);
    yaw = view = start.angle;
    velocity.set(0, 0);
    yawRate = steer = drift = forward = shake = 0;
    look.reset();
    blocked = false;
    prepare(pos);
    const y = height(pos.x, pos.z, pos.y, 3);
    if (y !== undefined) pos.y = y;
    level = pos.y;
    audio.gear = audio.shift = audio.nextBump = 0;
    updateSound(0, 0, false, false, 0);
    follow(0);
  }
  // Return the ground height at a corner-checked position, or nothing if the
  // centre or either leading corner is over water or off the map.
  function clear(x, z, sign) {
    const y = height(x, z, pos.y);
    if (y === undefined || !headroom(x, z, y, spec)) return;
    const dx = Math.sin(yaw), dz = Math.cos(yaw), nose = sign * spec.nose;
    for (const edge of [-spec.edge, spec.edge]) {
      const cx = dx * nose + dz * edge, cz = dz * nose - dx * edge;
      if (height(x + cx, z + cz, y, 1.5) === undefined || !headroom(x + cx, z + cz, y, spec)) return;
    }
    return y;
  }
  // Keep the whole body out of the walls. Each hit pushes back where it lands, so a glancing
  // one turns the car along the wall. Return the strength of the hardest hit.
  function collide(from, fromYaw) {
    const { x, z, hits, free } = touching(pos, yaw);
    if (!hits.length) return 0;
    let hardest = 0;
    for (const hit of hits) {
      const rx = hit.x - pos.x, rz = hit.z - pos.z;
      const lever = hit.nx * rz - hit.nz * rx;
      const closing = velocity.x * hit.nx + velocity.y * hit.nz + yawRate * lever;
      if (closing >= 0) continue;
      const push = -1.15 * closing / (1 + lever * lever / spec.inertia);
      const along = velocity.y * hit.nx - velocity.x * hit.nz;
      const scrape = THREE.MathUtils.clamp(along, -.2 * push, .2 * push);
      velocity.x += hit.nx * push + hit.nz * scrape;
      velocity.y += hit.nz * push - hit.nx * scrape;
      yawRate += lever * push / spec.inertia;
      hardest = Math.max(hardest, push);
    }
    if (free) {
      pos.x = x;
      pos.z = z;
    } else {
      // Wedged. Go back to the last clear place, unless that was inside a wall too.
      const stuck = pos.clone(), stuckYaw = yaw;
      pos.copy(from);
      yaw = fromYaw;
      yawRate = 0;
      if (touching(pos, yaw).hits.length) {
        pos.copy(stuck);
        yaw = stuckYaw;
      } else velocity.multiplyScalar(-.1);
    }
    return hardest;
  }
  function tick(now) {
    // After a long pause, the time of a frame can lie before the start.
    const dt = Math.min(.05, Math.max(0, now - last) / 1000);
    last = now;
    const pad = gamepad();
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
    if (!pad && !alive && !velocity.lengthSq() && !keys.size && !world.stale && resting < .00001 && !look.yaw && !look.pitch) {
      steer = 0;
      frame = requestAnimationFrame(tick);
      return;
    }
    const { throttle, brake, turn, handbrake } = read(pad);
    // Split the velocity into the car's own axes. Tyres resist sideways motion.
    // The handbrake locks the rear and starts a drift, which holds under power
    // until the driver straightens up. Hard cornering alone keeps grip.
    const fx = Math.sin(yaw), fz = Math.cos(yaw);
    forward = velocity.x * fx + velocity.y * fz;
    let side = velocity.x * fz - velocity.y * fx;
    const slow = (rate) => { forward -= Math.sign(forward) * Math.min(Math.abs(forward), rate * dt); };
    const braking = (brake > .05 && forward > .5) || (throttle > .05 && forward < -.5);
    model.tail.color.setHex(braking || handbrake ? 0xff5141 : 0xc72825, THREE.LinearSRGBColorSpace);
    if (brake > .05 && forward > .5) slow(spec.brake * brake);
    else if (brake > .05) forward -= Math.min(9, spec.acceleration) * brake * dt * Math.max(0, 1 + forward / spec.reverse);
    if (throttle > .05 && forward < -.5) slow(spec.brake * throttle);
    else if (throttle > .05) forward += spec.acceleration * throttle * dt * Math.max(0, 1 - (forward / spec.speed) ** 2);
    // Pavements, grass and bare ground drag more than the road.
    const offroad = road(pos.x, pos.z, pos.y, .6) === undefined;
    slow(.35 + .0012 * forward * forward + (offroad ? 2.5 : 0) + (handbrake ? 4 : 0));
    const slip = Math.abs(side);
    drift = handbrake || (drift && slip > 1.5) ? 1 : 0;
    const kept = Math.exp(-(handbrake ? 1.1 : drift ? (throttle > .3 ? 2.4 : 4.5) : spec.grip) * dt);
    if (drift && throttle > .3 && forward > 3) forward += slip * (1 - kept) * .4;
    side *= kept;
    // Answer the hand quickly, and faster still on the way back to the middle.
    const back = Math.abs(turn) < Math.abs(steer) || turn * steer < 0;
    steer += (turn - steer) * (1 - Math.exp(-(back ? 18 : pad ? 14 : 7) * dt));
    // Full lock eases with speed, with a limit on lateral acceleration outside a drift.
    const wheelbase = spec.axles[1] - spec.axles[0];
    const lock = .5 / (1 + Math.abs(forward) / 9);
    const wheel = steer * (drift ? lock : Math.min(lock, Math.atan(spec.corner * wheelbase * 9.81 / (forward * forward + 1e-6))));
    const target = forward * Math.tan(wheel) / wheelbase * (handbrake ? 1.6 : drift ? 1.35 : 1);
    yawRate += (target - yawRate) * (1 - Math.exp(-(drift ? 5 : 13) * dt));
    velocity.set(fx * forward + fz * side, fz * forward - fx * side);
    if (velocity.lengthSq() < 1e-4) velocity.set(0, 0);
    prepare(pos);
    const ground = height(pos.x, pos.z, pos.y, 2);
    if (ground !== undefined) pos.y = ground;
    // Substeps keep tyres from skipping narrow kerbs even at low frame rates.
    // Kerbs jolt the car, and water or the map edge stops it.
    const steps = Math.ceil((velocity.length() + Math.abs(yawRate) * Math.hypot(...spec.body)) * dt / .3);
    const sign = Math.sign(forward || 1);
    blocked = false;
    let bump = 0, hit = 0;
    for (let i = 0; i < steps && !blocked; i++) {
      const from = pos.clone(), fromYaw = yaw;
      yaw += yawRate * dt / steps;
      blocked = true;
      for (const angle of [0, .35, -.35, .7, -.7, 1.1, -1.1]) {
        turned.copy(velocity).rotateAround(zero, angle);
        const x = pos.x + turned.x * dt / steps, z = pos.z + turned.y * dt / steps;
        const y = clear(x, z, sign);
        if (y === undefined) continue;
        if (angle) {
          velocity.copy(turned).multiplyScalar(Math.cos(angle) * .92);
          bump = Math.max(bump, Math.min(1, Math.sin(Math.abs(angle)) * velocity.length() / 8));
        }
        if (Math.abs(y - pos.y) > .05) {
          velocity.multiplyScalar(.9);
          bump = Math.max(bump, .5);
        }
        pos.set(x, y, z);
        blocked = false;
        break;
      }
      if (blocked) {
        bump = Math.min(1, velocity.length() / 10);
        velocity.multiplyScalar(-.25);
      }
      hit = Math.max(hit, collide(from, fromYaw));
    }
    blocked ||= hit > 0 && velocity.length() < 1;
    bump = Math.max(bump, Math.min(1, hit / 10));
    model.spin(wheel, forward * dt, handbrake);
    model.simple(detail.simple);
    if (!detail.simple) driver.steer(spec.seat, 1.4 * wheel);
    const sliding = Math.min(1, Math.max(0, (slip - (handbrake ? .7 : 2.5)) / 4)) * Math.min(1, Math.abs(forward) / 4);
    puffTime -= dt;
    if (sliding > .1 && puffTime <= 0) {
      puffTime = .05 / sliding;
      emit(-1);
      emit(1);
    }
    updateSmoke(dt);
    if (bump) {
      shake = Math.max(shake, bump);
      if (bump > .05) rumble(blocked ? bump : bump * .5, bump, blocked ? 220 : 90);
    } else if (sliding > .1) rumble(0, .3 * sliding, 80);
    updateSound(forward, side, throttle > .05 && !braking, handbrake, bump);
    follow(dt, pad);
    frame = requestAnimationFrame(tick);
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
    scene.remove(model.car, smoke);
    controls.enabled = true;
    camera.fov = 40;
    camera.position.copy(pos).add(eye.set(-24, 32, 34));
    controls.update();
    redraw();
  }
  // Get out and leave the car where it is. Return its place and half its width and length.
  function leave() {
    halt();
    driver.person.removeFromParent();
    scene.remove(smoke);
    velocity.set(0, 0);
    yawRate = 0;
    world.park(pos.x, pos.z, yaw, ...spec.body, pos.y, pos.y + spec.height);
    return { position: pos, yaw, body: spec.body };
  }
  function tidy() {
    world.park();
    scene.remove(model.car);
  }
  function run() {
    world.park();
    active = true;
    quiet = false;
    ui.enter('drive');
    controls.enabled = false;
    model.cabin.add(driver.person);
    scene.add(model.car, smoke);
    for (const sprite of puffs) sprite.visible = false;
    previous = gamepad()?.buttons.map(b => b.pressed) ?? [];
    startSound();
    // Bring the camera over, even if the car stands still.
    resting = 1;
    last = performance.now();
    frame = requestAnimationFrame(tick);
  }
  function begin(along) {
    const found = along && findStart(false, along) || findStart();
    if (!found) return false;
    start = found;
    run();
    reset();
    return true;
  }
  // From afar only simplified ground is loaded, so move closer before starting. Return false if there is no road.
  function begins(x, z) {
    controls.target.set(x, controls.target.y, z);
    if (groundMeshes().some(mesh => near(mesh, controls.target))) return begin();
    teleport(x, z);
    return true;
  }
  // Start on the nearest road to a point, if possible along a heading. Without a height, that is the heading of a street there.
  function teleport(x, z, y, heading) {
    stop();
    arrive(x, z, () => begin(y === undefined && heading !== undefined), y, heading);
  }
  const commands = { KeyF: 'out', KeyR: 'restart', KeyQ: 'last', KeyE: 'next', KeyV: 'camera' };
  const controlKeys = new Set(['KeyW', 'KeyA', 'KeyS', 'KeyD', 'ArrowUp', 'ArrowLeft', 'ArrowDown', 'ArrowRight',
    'Space', 'KeyC']);
  addEventListener('keydown', e => {
    if (!active || ui.open || !(e.code in commands || controlKeys.has(e.code))) return;
    e.preventDefault();
    // A minimap drop starts driving outside a click, so wake the audio on the first key.
    resumeSound(audio?.ctx);
    if (e.code in commands) {
      if (!e.repeat) command(commands[e.code]);
    } else keys.add(e.code);
  });
  addEventListener('keyup', e => keys.delete(e.code));
  addEventListener('blur', () => keys.clear());
  document.addEventListener('visibilitychange', () => {
    if (document.hidden) stopSound();
    else if (active && !ui.paused) startSound();
  });
  renderer.domElement.addEventListener('pointermove', e => {
    if (active && e.buttons) look.add(e.movementX * .004, e.movementY * .004);
  });
  return { get shape() { return active && { object: model.car, way: 'drive', kind: spec.id, turn: steer * .5 }; },
    dress: driver.dress, get active() { return active; }, get heading() { return active ? yaw : undefined; }, stop, leave, resume: run, tidy, teleport, findStart, start: begins, step, restart: reset,
    look, get kind() { return spec.name; }, get muted() { return muted; }, mute() {
      muted = !muted;
      if (active && !ui.paused) startSound();
    } };
}
