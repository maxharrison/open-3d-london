import * as THREE from 'three';
import { setupCollision } from './collide.js';
import { linear } from './materials.js';

export function setupDriving({ renderer, scene, camera, controls, redraw, groundMeshes, bridgeTops, busy, button, hud }) {
  const world = setupCollision(scene, groundMeshes, bridgeTops);
  const { near, prepare, updateGround, height, pushOut, sweep } = world;
  const road = (x, z, y, limit) => height(x, z, y, limit, true);

  // Half the car's width and length.
  const body = [.98, 2.22];
  // Look for a straight run of road near the selected point. Prefer a heading
  // close to the current view when both directions are open.
  function findStart() {
    const p = controls.target;
    prepare(p);
    const heading = Math.atan2(p.x - camera.position.x, p.z - camera.position.z);
    let best, score = -Infinity;
    for (let r = 0; r <= 60; r += 1.5) {
      const count = Math.max(1, Math.ceil(4 * r));
      for (let i = 0; i < count; i++) {
        const a = 2 * Math.PI * i / count;
        const x = p.x + r * Math.sin(a), z = p.z + r * Math.cos(a);
        const y = road(x, z, p.y, Infinity);
        if (y === undefined) continue;
        for (let j = 0; j < 32; j++) {
          const angle = heading + j * Math.PI / 16;
          const dx = Math.sin(angle), dz = Math.cos(angle);
          if ([-1, 1].some(k => road(x + k * dz, z - k * dx, y) === undefined)) continue;
          if (pushOut(x, z, angle, ...body, y + .3, y + 1.2).hits.length) continue;
          let distance = 0;
          for (const d of [-2, 2, 4, 7, 11, 16, 22]) {
            if (road(x + d * dx, z + d * dz, y, 1 + Math.abs(d) * .15) === undefined) break;
            distance = d;
          }
          const rank = distance + 3 * Math.cos(angle - heading) - r - 2 * Math.abs(y - p.y);
          if (distance >= 4 && rank > score) {
            best = { position: new THREE.Vector3(x, y, z), angle };
            score = rank;
          }
        }
      }
      if (best && r >= 6) break;
    }
    if (!best) return;
    // Refine the heading with both front tyres, so a long straight bridge
    // doesn't start with the car pointing a few degrees towards the kerb.
    const { x, y, z } = best.position;
    const coarse = best.angle;
    let run = 0;
    for (let j = -12; j <= 12; j++) {
      const angle = coarse + j * Math.PI / 180;
      const dx = Math.sin(angle), dz = Math.cos(angle);
      let h = y;
      for (let d = 1; d <= 60; d++) {
        const px = x + dx * d, pz = z + dz * d;
        h = road(px, pz, h);
        if (h === undefined || road(px + dz * .8, pz - dx * .8, h) === undefined ||
            road(px - dz * .8, pz + dx * .8, h) === undefined) break;
        if (d - Math.abs(j) * .05 > run) {
          run = d - Math.abs(j) * .05;
          best.angle = angle;
        }
      }
    }
    return best;
  }

  // A low two-door coupé with a rear wing, stripes and underglow. The wheels
  // sit in their own groups so the front pair steers and all four spin.
  const car = new THREE.Group();
  const paint = new THREE.MeshPhysicalMaterial({ color: linear(0xe82a00), metalness: .1, roughness: .4, clearcoat: .3, clearcoatRoughness: .1 });
  const trim = new THREE.MeshStandardMaterial({ color: linear(0x15171b), metalness: .3, roughness: .45 });
  const glass = new THREE.MeshStandardMaterial({ color: linear(0x050e17), metalness: .2, roughness: .08 });
  const rubber = new THREE.MeshStandardMaterial({ color: linear(0x141619), roughness: .9 });
  const rim = new THREE.MeshStandardMaterial({ color: linear(0xc9ced3), metalness: .85, roughness: .25 });
  const tail = new THREE.MeshBasicMaterial({ color: linear(0xc72825) });
  const lamp = new THREE.MeshBasicMaterial({ color: linear(0xeaf6ff) });
  function part(geometry, material, x, y, z, parent = car) {
    const mesh = new THREE.Mesh(geometry, material);
    mesh.position.set(x, y, z);
    mesh.castShadow = true;
    parent.add(mesh);
    return mesh;
  }
  function box(material, w, h, l, x, y, z, parent) {
    return part(new THREE.BoxGeometry(w, h, l), material, x, y, z, parent);
  }
  // Join bevelled horizontal sections to give the body sloping shoulders and glass.
  function shell(material, sections, offset = 0) {
    const vertices = [], faces = [];
    for (const [y, w, rear, front, bevel] of sections) {
      const n = vertices.length / 3;
      for (const [x, z] of [[-w+bevel,rear], [w-bevel,rear], [w,rear+bevel], [w,front-bevel],
                            [w-bevel,front], [-w+bevel,front], [-w,front-bevel], [-w,rear+bevel]]) {
        vertices.push(x, y, z);
      }
      if (n) for (let i = 0; i < 8; i++) {
        const a = n+i, b = n+(i+1)%8;
        faces.push(a-8, a, b, a-8, b, b-8);
      }
    }
    const top = vertices.length / 3 - 8;
    for (let i = 1; i < 7; i++) faces.push(top, top+i+1, top+i);
    const geometry = new THREE.BufferGeometry();
    geometry.setAttribute('position', new THREE.Float32BufferAttribute(vertices, 3));
    geometry.setIndex(faces);
    const panels = geometry.toNonIndexed();
    panels.computeVertexNormals();
    part(panels, material, offset, 0, 0);
  }
  shell(paint, [[.18,.84,-2.08,2.1,.24], [.42,.94,-2.17,2.18,.22], [.62,.94,-2.15,2.06,.26], [.76,.86,-2.04,1.7,.32]]);
  shell(glass, [[.76,.8,-1.62,1.1,.26], [1.14,.6,-.98,.2,.2]]);
  shell(paint, [[1.14,.61,-1.02,.23,.2], [1.2,.54,-.86,.08,.2]]);
  for (const side of [-1, 1]) {
    shell(trim, [[.755,.12,-2.02,1.68,.04], [.77,.12,-2.02,1.68,.04]], .22 * side);
    shell(trim, [[1.195,.12,-.85,.07,.04], [1.21,.12,-.85,.07,.04]], .22 * side);
    box(trim, .08, .12, 2.5, .95 * side, .26, 0);
    box(trim, .06, .22, .12, .48 * side, .86, -1.86);
    box(trim, .04, .18, .36, .8 * side, .98, -1.92);
    box(lamp, .44, .06, .05, .56 * side, .58, 2.1);
    box(paint, .18, .09, .14, .9 * side, .95, .55);
    part(new THREE.CylinderGeometry(.06, .06, .1, 12), rim, .3 * side, .27, -2.17).rotation.x = Math.PI / 2;
  }
  box(trim, 1.6, .04, .32, 0, 1, -1.92).rotation.x = -.08;
  box(trim, 1.8, .05, .3, 0, .17, 2.12);
  box(trim, 1.5, .14, .22, 0, .23, -2.1);
  box(tail, 1.5, .06, .05, 0, .66, -2.16);
  const wheels = [];
  for (const side of [-1, 1]) for (const axle of [-1.3, 1.3]) {
    const pivot = new THREE.Group(), spin = new THREE.Group();
    pivot.position.set(.84 * side, .34, axle);
    pivot.add(spin);
    car.add(pivot);
    part(new THREE.CylinderGeometry(.34, .34, .26, 24), rubber, 0, 0, 0, spin).rotation.z = Math.PI / 2;
    part(new THREE.CylinderGeometry(.23, .23, .27, 18), rim, 0, 0, 0, spin).rotation.z = Math.PI / 2;
    for (let k = 0; k < 3; k++) box(trim, .275, .05, .42, 0, 0, 0, spin).rotation.x = k * Math.PI / 3;
    wheels.push({ pivot, spin, front: axle > 0 });
  }
  function glowTexture(inner, outer) {
    const canvas = document.createElement('canvas');
    canvas.width = canvas.height = 64;
    const context = canvas.getContext('2d');
    const gradient = context.createRadialGradient(32, 32, 0, 32, 32, 32);
    gradient.addColorStop(0, inner);
    gradient.addColorStop(1, outer);
    context.fillStyle = gradient;
    context.fillRect(0, 0, 64, 64);
    return new THREE.CanvasTexture(canvas);
  }
  const glow = new THREE.Mesh(new THREE.PlaneGeometry(3, 5.4), new THREE.MeshBasicMaterial({
    map: glowTexture('#fff', '#0000'), color: linear(0x22d8ff), transparent: true, opacity: .8,
    blending: THREE.AdditiveBlending, depthWrite: false }));
  glow.rotation.x = -Math.PI / 2;
  glow.position.y = .05;
  car.add(glow);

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
    car.localToWorld(wheelPoint.set(.84 * side, .15, -1.3));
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
      const ctx = new AudioContext();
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
    audio.ctx.resume();
    audio.out.setTargetAtTime(muted ? 0 : .65, audio.ctx.currentTime, .06);
  }
  const gears = [7, 12, 18, 25, 32, 40];
  function updateSound(forward, side, power, handbrake, bump) {
    const t = audio.ctx.currentTime, speed = Math.abs(forward);
    // Leave room between upshifts and downshifts so cruising holds a gear.
    const gear = audio.gear;
    while (audio.gear < gears.length - 1 && speed > gears[audio.gear]) audio.gear++;
    while (audio.gear && speed < gears[audio.gear - 1] * .72) audio.gear--;
    if (gear !== audio.gear) audio.shift = t + .14;
    const load = power && t >= audio.shift ? 1 : 0;
    const rpm = Math.max(840 + load * 650, 4800 * speed / gears[audio.gear]);
    audio.rpm.setTargetAtTime(rpm / 60, t, .09);
    audio.tone.setTargetAtTime(105 + rpm * .08 + load * 320, t, .08);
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
    audio.out.setTargetAtTime(0, audio.ctx.currentTime, .025);
  }

  // Read the keyboard and the first connected gamepad. A PS5 controller uses the
  // standard layout: left stick steers, R2 accelerates, L2 brakes and reverses,
  // Cross or Square is the handbrake.
  const keys = new Set();
  const held = (...codes) => codes.some(code => keys.has(code));
  function gamepad() {
    for (const pad of navigator.getGamepads?.() ?? []) if (pad?.connected) return pad;
  }
  function read(pad) {
    let throttle = Number(held('KeyW', 'ArrowUp')), brake = Number(held('KeyS', 'ArrowDown'));
    let turn = Number(held('KeyA', 'ArrowLeft')) - Number(held('KeyD', 'ArrowRight'));
    let handbrake = held('ShiftLeft', 'ShiftRight');
    if (pad) {
      const button = i => pad.buttons[i]?.value ?? 0;
      throttle = Math.max(throttle, button(7));
      brake = Math.max(brake, button(6));
      const x = pad.axes[0] ?? 0;
      const stick = Math.abs(x) < .08 ? 0 : Math.sign(x) * ((Math.abs(x) - .08) / .92) ** 1.6;
      if (Math.abs(stick) > Math.abs(turn)) turn = -stick;
      handbrake ||= button(0) > .5 || button(2) > .5;
    }
    return { throttle, brake, turn, handbrake };
  }
  let previous = [], nextRumble = 0;
  function buttons(pad) {
    pad.buttons.forEach((button, i) => {
      if (button.pressed && !previous[i]) command({ 3: 'restart', 8: 'mute', 9: 'exit' }[i]);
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
    if (name === 'exit') stop();
    else if (name === 'restart') reset();
    else if (name === 'mute') {
      muted = !muted;
      startSound();
      follow(0, gamepad());
    }
  }

  // Where the car is. What you see rides a little behind it in height and pitch, to soften kerbs.
  const pos = new THREE.Vector3();
  const velocity = new THREE.Vector2(), turned = new THREE.Vector2(), zero = new THREE.Vector2();
  const eye = new THREE.Vector3(), aim = new THREE.Vector3();
  let active = false;
  let start, frame, last, yaw, yawRate, view, look = 0, lift = 0, steer, drift, forward, shake, blocked, teleporting, puffTime = 0, resting = 0, level = 0, pitch = 0;
  function follow(dt, pad) {
    const x = Math.sin(yaw), z = Math.cos(yaw);
    const front = height(pos.x + x * 1.3, pos.z + z * 1.3, pos.y) ?? pos.y;
    const back = height(pos.x - x * 1.3, pos.z - z * 1.3, pos.y) ?? pos.y;
    const soften = 1 - Math.exp(-14 * dt);
    level += (pos.y - level) * soften;
    pitch += (-Math.atan2(front - back, 2.6) - pitch) * soften;
    car.position.set(pos.x, level, pos.z);
    car.rotation.set(pitch, yaw, 0, 'YXZ');
    controls.target.copy(pos);
    // Let the camera trail the car's heading, so a slide or spin stays readable.
    // Pull back and widen the view with speed, and shake it on impacts. The
    // right stick swings the camera round the car and springs back on release.
    const speed = Math.abs(forward);
    view += Math.atan2(Math.sin(yaw - view), Math.cos(yaw - view)) * (1 - Math.exp(-4 * dt));
    const stick = i => Math.abs(pad?.axes[i] ?? 0) < .12 ? 0 : pad.axes[i];
    look += (-stick(2) * Math.PI - look) * (1 - Math.exp(-8 * dt));
    lift += (stick(3) * 2.5 - lift) * (1 - Math.exp(-8 * dt));
    const angle = view + look;
    camera.fov += (40 + Math.min(22, speed * .55) - camera.fov) * (1 - Math.exp(-3 * dt));
    const distance = 7.6 + speed * .06;
    eye.set(pos.x - Math.sin(angle) * distance, level + Math.max(1.2, 3.1 + speed * .012 + lift), pos.z - Math.cos(angle) * distance);
    const last = camera.position.clone();
    camera.position.lerp(eye, 1 - Math.exp(-10 * dt));
    if (shake > .01) {
      camera.position.x += (Math.random() - .5) * shake * .4;
      camera.position.y += (Math.random() - .5) * shake * .4;
      shake *= Math.exp(-10 * dt);
    }
    // Pull the camera in towards the car where a wall is in the way, and keep it above the ground.
    camera.position.copy(sweep(aim.set(pos.x, pos.y + 1.1, pos.z), camera.position, .4));
    const ground = height(camera.position.x, camera.position.z, pos.y, 4);
    if (ground !== undefined) camera.position.y = Math.max(camera.position.y, ground + .6);
    resting = last.distanceToSquared(camera.position);
    camera.lookAt(aim.set(pos.x + Math.sin(angle) * 3, level + .95, pos.z + Math.cos(angle) * 3));
    const help = pad ? 'R2 accelerate · L2 brake · ✕ handbrake · △ restart · Create ' + (muted ? 'unmute' : 'mute') + ' · Options exit'
      : 'WASD / arrows · Space brake · Shift handbrake · R restart · M ' + (muted ? 'unmute' : 'mute') + ' · Esc exit';
    hud.textContent = Math.round(speed * 2.237) + ' mph' + (forward < -.3 ? ' · Reverse' : '') +
      (blocked ? ' · Blocked' : '') + ' · ' + help;
    redraw();
  }
  function reset() {
    pos.copy(start.position);
    yaw = view = start.angle;
    velocity.set(0, 0);
    yawRate = steer = drift = forward = shake = look = lift = 0;
    blocked = false;
    prepare(pos);
    const y = height(pos.x, pos.z, pos.y, 3);
    if (y !== undefined) pos.y = y;
    level = pos.y;
    audio.gear = audio.shift = audio.nextBump = 0;
    updateSound(0, 0, false, false, 0);
    follow(1);
  }
  // Return the ground height at a corner-checked position, or nothing if the
  // centre or either leading corner is over water or off the map.
  function clear(x, z, sign) {
    const y = height(x, z, pos.y);
    if (y === undefined) return;
    const dx = Math.sin(yaw), dz = Math.cos(yaw), nose = sign * 2.1;
    for (const edge of [-.9, .9]) {
      const cx = dx * nose + dz * edge, cz = dz * nose - dx * edge;
      if (height(x + cx, z + cz, y, 1.5) === undefined) return;
    }
    return y;
  }
  // Keep the whole body out of the walls. Each hit pushes back where it lands, so a glancing
  // one turns the car along the wall. Return the strength of the hardest hit.
  const inertia = 1.9;
  const touching = () => pushOut(pos.x, pos.z, yaw, ...body, pos.y + .3, pos.y + 1.2);
  function collide(from, fromYaw) {
    const { x, z, hits, free } = touching();
    if (!hits.length) return 0;
    let hardest = 0;
    for (const hit of hits) {
      const rx = hit.x - pos.x, rz = hit.z - pos.z;
      const lever = hit.nx * rz - hit.nz * rx;
      const closing = velocity.x * hit.nx + velocity.y * hit.nz + yawRate * lever;
      if (closing >= 0) continue;
      const push = -1.15 * closing / (1 + lever * lever / inertia);
      const along = velocity.y * hit.nx - velocity.x * hit.nz;
      const scrape = THREE.MathUtils.clamp(along, -.2 * push, .2 * push);
      velocity.x += hit.nx * push + hit.nz * scrape;
      velocity.y += hit.nz * push - hit.nx * scrape;
      yawRate += lever * push / inertia;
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
      if (touching().hits.length) {
        pos.copy(stuck);
        yaw = stuckYaw;
      } else velocity.multiplyScalar(-.1);
    }
    return hardest;
  }
  function tick(now) {
    const dt = Math.min(.05, (now - last) / 1000);
    last = now;
    const pad = gamepad();
    if (pad) buttons(pad);
    if (!active) return;
    if (!pad && !alive && !velocity.lengthSq() && !keys.size && !world.stale && resting < .00001) {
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
    const braking = held('Space') || (brake > .05 && forward > .5) || (throttle > .05 && forward < -.5);
    tail.color.setHex(braking || handbrake ? 0xff5141 : 0xc72825, THREE.LinearSRGBColorSpace);
    if (held('Space')) slow(24);
    if (brake > .05 && forward > .5) slow(24 * brake);
    else if (brake > .05) forward -= 9 * brake * dt * Math.max(0, 1 + forward / 11);
    if (throttle > .05 && forward < -.5) slow(24 * throttle);
    else if (throttle > .05) forward += 15 * throttle * dt * Math.max(0, 1 - (forward / 41) ** 2);
    // Pavements, grass and bare ground drag more than the road.
    const offroad = road(pos.x, pos.z, pos.y, .6) === undefined;
    slow(.35 + .0012 * forward * forward + (offroad ? 2.5 : 0) + (handbrake ? 4 : 0));
    const slip = Math.abs(side);
    drift = handbrake || (drift && slip > 1.5) ? 1 : 0;
    const kept = Math.exp(-(handbrake ? 1.1 : drift ? (throttle > .3 ? 2.4 : 4.5) : 11) * dt);
    if (drift && throttle > .3 && forward > 3) forward += slip * (1 - kept) * .4;
    side *= kept;
    // Answer the hand quickly, and faster still on the way back to the middle.
    const back = Math.abs(turn) < Math.abs(steer) || turn * steer < 0;
    steer += (turn - steer) * (1 - Math.exp(-(back ? 18 : pad ? 14 : 7) * dt));
    // Full lock eases with speed, and never corners harder than 2.6 g without a drift.
    const lock = .5 / (1 + Math.abs(forward) / 9);
    const wheel = steer * (drift ? lock : Math.min(lock, Math.atan(2.6 * 2.6 * 9.81 / (forward * forward + 1e-6))));
    const target = forward * Math.tan(wheel) / 2.6 * (handbrake ? 1.6 : drift ? 1.35 : 1);
    yawRate += (target - yawRate) * (1 - Math.exp(-(drift ? 5 : 13) * dt));
    velocity.set(fx * forward + fz * side, fz * forward - fx * side);
    if (velocity.lengthSq() < 1e-4) velocity.set(0, 0);
    prepare(pos);
    const ground = height(pos.x, pos.z, pos.y, 2);
    if (ground !== undefined) pos.y = ground;
    // Substeps keep tyres from skipping narrow kerbs even at low frame rates.
    // Kerbs jolt the car, and water or the map edge stops it.
    const steps = Math.ceil((velocity.length() + Math.abs(yawRate) * 2.4) * dt / .3);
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
    for (const w of wheels) {
      if (w.front) w.pivot.rotation.y = wheel;
      if (w.front || !handbrake) w.spin.rotation.x += forward * dt / .34;
    }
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
  function stop() {
    if (!active) return;
    cancelAnimationFrame(frame);
    stopSound();
    keys.clear();
    active = false;
    scene.remove(car, smoke);
    controls.enabled = true;
    camera.fov = 40;
    camera.position.copy(pos).add(eye.set(-24, 32, 34));
    controls.update();
    button.textContent = 'Drive';
    button.setAttribute('aria-pressed', 'false');
    hud.hidden = true;
    redraw();
  }
  function begin() {
    start = findStart();
    hud.hidden = false;
    if (!start) {
      hud.textContent = 'No road nearby. Focus on a loaded road and try again.';
      setTimeout(() => { if (!active) hud.hidden = true; }, 4000);
      return;
    }
    active = true;
    button.blur();
    button.textContent = 'Exit drive';
    button.setAttribute('aria-pressed', 'true');
    controls.enabled = false;
    scene.add(car, smoke);
    for (const sprite of puffs) sprite.visible = false;
    previous = gamepad()?.buttons.map(b => b.pressed) ?? [];
    startSound();
    reset();
    last = performance.now();
    frame = requestAnimationFrame(tick);
  }
  // From afar only simplified ground is loaded, so move closer before starting.
  button.onclick = () => {
    if (active) stop();
    else if (groundMeshes().some(mesh => near(mesh, controls.target))) begin();
    else teleport(controls.target.x, controls.target.z);
  };
  // Move the view to a point, wait for its detailed tiles, then start on the
  // nearest road. Keep the current height so a viaduct click prefers the same level.
  function teleport(x, z) {
    const y = active ? pos.y : controls.target.y;
    stop();
    controls.target.set(x, y, z);
    camera.position.copy(controls.target).add(eye.set(-24, 32, 34));
    controls.update();
    redraw();
    if (teleporting) return;
    teleporting = true;
    hud.hidden = false;
    hud.textContent = 'Loading streets…';
    let frames = 0;
    (function wait() {
      if (++frames < 3 || busy()) return requestAnimationFrame(wait);
      teleporting = false;
      begin();
    })();
  }
  const commands = { Escape: 'exit', KeyR: 'restart', KeyM: 'mute' };
  const controlKeys = new Set(['KeyW', 'KeyA', 'KeyS', 'KeyD', 'ArrowUp', 'ArrowLeft', 'ArrowDown', 'ArrowRight',
    'Space', 'ShiftLeft', 'ShiftRight']);
  addEventListener('keydown', e => {
    if (!active || !(e.code in commands || controlKeys.has(e.code))) return;
    e.preventDefault();
    // A minimap drop starts driving outside a click, so wake the audio on the first key.
    audio?.ctx.resume();
    if (e.code in commands) {
      if (!e.repeat) command(commands[e.code]);
    } else keys.add(e.code);
  });
  addEventListener('keyup', e => keys.delete(e.code));
  addEventListener('blur', () => keys.clear());
  return { get active() { return active; }, get heading() { return active ? yaw : undefined; }, stop, teleport, updateGround };
}
