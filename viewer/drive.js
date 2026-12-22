import * as THREE from 'three';
import { linear } from './materials.js';

// Sample the visible ground triangles, including their smoothed heights. Index only
// nearby meshes, and let old indices go when the viewer swaps or unloads a tile.
export function setupDriving({ renderer, scene, camera, controls, redraw, groundMeshes, bridgeTops, busy, button, hud }) {
  const roads = new Set(['road', 'paved_road', 'sett_road', 'bus_lane', 'crossing', 'marking', 'yellow_marking']);
  const undrivable = new Set(['river', 'lake', 'fountain', 'kerb']);
  const indices = new WeakMap();
  let nearby = [], centre = new THREE.Vector3(Infinity, 0, Infinity);
  function updateGround() {
    centre.x = Infinity;
  }
  function indexRoads(mesh) {
    const geometry = mesh.geometry;
    if (indices.has(geometry)) return indices.get(geometry);
    const cells = new Map();
    const xyz = geometry.attributes.position.array;
    const ids = geometry.index?.array;
    const groups = ids ? geometry.groups : [{ start: 0, count: xyz.length / 3 }];
    for (const group of groups) {
      const kind = mesh.userData.kind ?? geometry.userData.kinds[group.materialIndex];
      if (undrivable.has(kind)) continue;
      for (let i = group.start; i < group.start + group.count; i += 3) {
        const a = 3 * (ids ? ids[i] : i), b = 3 * (ids ? ids[i+1] : i+1), c = 3 * (ids ? ids[i+2] : i+2);
        const x = xyz[a], z = xyz[a+2], bx = xyz[b] - x, bz = xyz[b+2] - z, cx = xyz[c] - x, cz = xyz[c+2] - z;
        const det = bx * cz - cx * bz;
        if (!det) continue;
        const tri = [x, z, cz / det, -cx / det, -bz / det, bx / det, xyz[a+1], xyz[b+1] - xyz[a+1], xyz[c+1] - xyz[a+1],
                     roads.has(kind)];
        const x0 = Math.floor(Math.min(x, xyz[b], xyz[c]) / 4), x1 = Math.floor(Math.max(x, xyz[b], xyz[c]) / 4);
        const z0 = Math.floor(Math.min(z, xyz[b+2], xyz[c+2]) / 4), z1 = Math.floor(Math.max(z, xyz[b+2], xyz[c+2]) / 4);
        for (let u = x0; u <= x1; u++) for (let v = z0; v <= z1; v++) {
          const key = u * 65536 + v;
          if (!cells.has(key)) cells.set(key, []);
          cells.get(key).push(tri);
        }
      }
    }
    indices.set(geometry, cells);
    return cells;
  }
  // Index the bottom edge of each building wall, so visible façades stop the car.
  // Each wall quad starts with two base corners and then the top of the second.
  let walls;
  function indexWalls(mesh) {
    const geometry = mesh.geometry;
    if (indices.has(geometry)) return indices.get(geometry);
    const cells = new Map();
    const xyz = geometry.attributes.position.array;
    for (let i = 0; i < xyz.length; i += 9) {
      if (xyz[i+1] !== xyz[i+4] || xyz[i+3] !== xyz[i+6] || xyz[i+5] !== xyz[i+8] || xyz[i+7] <= xyz[i+4]) continue;
      const wall = [xyz[i], xyz[i+2], xyz[i+3], xyz[i+5], xyz[i+1], xyz[i+7]];
      for (let u = Math.floor(Math.min(wall[0], wall[2]) / 4); u <= Math.floor(Math.max(wall[0], wall[2]) / 4); u++) {
        for (let v = Math.floor(Math.min(wall[1], wall[3]) / 4); v <= Math.floor(Math.max(wall[1], wall[3]) / 4); v++) {
          const key = u * 65536 + v;
          if (!cells.has(key)) cells.set(key, []);
          cells.get(key).push(wall);
        }
      }
    }
    indices.set(geometry, cells);
    return cells;
  }
  // Check whether a corner moving from a to b passes through a wall at the car's height.
  function hitsWall(ax, az, bx, bz, y) {
    if (!walls) return false;
    const cross = (x0, z0, x1, z1, x, z) => (x1 - x0) * (z - z0) - (z1 - z0) * (x - x0);
    for (const key of new Set([Math.floor(ax / 4) * 65536 + Math.floor(az / 4), Math.floor(bx / 4) * 65536 + Math.floor(bz / 4)])) {
      for (const w of walls.get(key) ?? []) {
        if (w[4] > y + 1.4 || w[5] < y + .3) continue;
        if (cross(w[0], w[1], w[2], w[3], ax, az) * cross(w[0], w[1], w[2], w[3], bx, bz) < 0 &&
            cross(ax, az, bx, bz, w[0], w[1]) * cross(ax, az, bx, bz, w[2], w[3]) < 0) return true;
      }
    }
    return false;
  }
  function prepare(point) {
    const buildings = scene.children.find(child => child.userData.kind === 'buildings');
    walls = buildings && indexWalls(buildings);
    if (centre.distanceTo(point) < 30) return;
    centre.copy(point);
    nearby = [...groundMeshes(), ...bridgeTops].filter(mesh => {
      if (!mesh.geometry.boundingBox) mesh.geometry.computeBoundingBox();
      return mesh.geometry.boundingBox.distanceToPoint(point) < 100;
    }).map(indexRoads);
  }
  // Choose the surface closest to the previous height, so crossing beneath a
  // viaduct doesn't teleport the car to its deck.
  function height(x, z, y, limit = .85, roadsOnly = false) {
    let best;
    const key = Math.floor(x / 4) * 65536 + Math.floor(z / 4);
    for (const cells of nearby) {
      const tris = cells.get(key);
      if (!tris) continue;
      for (const t of tris) {
        if (roadsOnly && !t[9]) continue;
        const dx = x - t[0], dz = z - t[1];
        const u = dx*t[2] + dz*t[3], v = dx*t[4] + dz*t[5];
        if (u < -1e-6 || v < -1e-6 || u + v > 1.000001) continue;
        const h = t[6] + u*t[7] + v*t[8];
        if (Math.abs(h - y) < limit) {
          limit = Math.abs(h - y);
          best = h;
        }
      }
    }
    return best;
  }
  const road = (x, z, y, limit) => height(x, z, y, limit, true);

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

  const car = new THREE.Group();
  const body = new THREE.MeshStandardMaterial({ color: linear(0x0758bb), metalness: .36, roughness: .32 });
  const glass = new THREE.MeshStandardMaterial({ color: linear(0x050e17), roughness: .22 });
  const rubber = new THREE.MeshStandardMaterial({ color: linear(0x171c21) });
  const tail = new THREE.MeshBasicMaterial({ color: linear(0xc72825) });
  const white = new THREE.MeshBasicMaterial({ color: linear(0xfff1cd) });
  function part(geometry, material, x, y, z) {
    const mesh = new THREE.Mesh(geometry, material);
    mesh.position.set(x, y, z);
    mesh.castShadow = true;
    car.add(mesh);
    return mesh;
  }
  function box(material, w, h, l, x, y, z) {
    return part(new THREE.BoxGeometry(w, h, l), material, x, y, z);
  }
  // Join bevelled horizontal sections to give the body sloping shoulders and glass.
  function shell(material, sections) {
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
    part(panels, material, 0, 0, 0);
  }
  shell(body, [[.24,.79,-1.91,1.9,.19], [.49,.88,-2,2,.16], [.84,.86,-1.95,1.92,.16], [.96,.8,-1.77,1.46,.2]]);
  shell(glass, [[.96,.79,-1.69,1.24,.16], [1.43,.67,-1.17,.52,.14]]);
  shell(body, [[1.43,.69,-1.25,.54,.14], [1.49,.62,-1.08,.43,.17]]);
  box(rubber, 1.48, .13, .09, 0, .34, -1.97);
  box(rubber, 1.44, .17, .095, 0, .75, -1.94);
  box(tail, .48, .035, .05, 0, 1.425, -1.25);
  box(new THREE.MeshBasicMaterial({ color: linear(0xf7bd31) }), .49, .12, .045, 0, .53, -2);
  const rim = new THREE.MeshStandardMaterial({ color: linear(0x879098), metalness: .6 });
  for (const side of [-1, 1]) {
    box(tail, .43, .08, .05, .52 * side, .77, -1.98);
    box(tail, .085, .13, .05, .7 * side, .73, -1.98);
    box(white, .39, .12, .07, .56 * side, .76, 1.95);
    box(rubber, .045, .49, .1, .73 * side, 1.19, -.32).rotation.z = side * .24;
    box(body, .21, .11, .15, .87 * side, 1.03, .73);
    for (const axle of [-1.24, 1.24]) {
      part(new THREE.CylinderGeometry(.33, .33, .22, 20), rubber, .8 * side, .33, axle).rotation.z = Math.PI / 2;
      part(new THREE.CylinderGeometry(.205, .205, .025, 16), rim, .91 * side, .33, axle).rotation.z = Math.PI / 2;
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
  const gears = [7, 11, 16, 21, 27];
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

  const keys = new Set();
  const held = (...codes) => codes.some(code => keys.has(code));
  const pos = car.position;
  const velocity = new THREE.Vector2();
  const eye = new THREE.Vector3(), aim = new THREE.Vector3();
  let active = false, start, frame, last, yaw, view, steer, blocked, teleporting;
  function follow(dt) {
    const x = Math.sin(yaw), z = Math.cos(yaw);
    const front = height(pos.x + x * 1.24, pos.z + z * 1.24, pos.y) ?? pos.y;
    const back = height(pos.x - x * 1.24, pos.z - z * 1.24, pos.y) ?? pos.y;
    car.rotation.set(-Math.atan2(front - back, 2.48), yaw, 0, 'YXZ');
    controls.target.copy(pos);
    // Let the camera trail the car's heading, so a slide or spin stays readable.
    view += Math.atan2(Math.sin(yaw - view), Math.cos(yaw - view)) * (1 - Math.exp(-4 * dt));
    eye.set(pos.x - Math.sin(view) * 8.7, pos.y + 3.8, pos.z - Math.cos(view) * 8.7);
    camera.position.lerp(eye, 1 - Math.exp(-10 * dt));
    camera.lookAt(aim.set(pos.x + Math.sin(view) * 3, pos.y + .95, pos.z + Math.cos(view) * 3));
    const speed = velocity.x * x + velocity.y * z;
    hud.textContent = Math.round(Math.abs(speed) * 2.237) + ' mph' + (speed < -.3 ? ' · Reverse' : '') +
      (blocked ? ' · Blocked' : '') + ' · WASD / arrows · Space brake · Shift handbrake · M ' + (muted ? 'unmute' : 'mute') + ' · R reset · Esc exit';
    redraw();
  }
  function reset() {
    pos.copy(start.position);
    yaw = view = start.angle;
    velocity.set(0, 0);
    steer = 0;
    blocked = false;
    prepare(pos);
    audio.gear = audio.shift = audio.nextBump = 0;
    updateSound(0, 0, false, false, 0);
    follow(1);
  }
  function tick(now) {
    const dt = Math.min(.05, (now - last) / 1000);
    last = now;
    if (!velocity.lengthSq() && !keys.size && centre.x !== Infinity && camera.position.distanceToSquared(eye) < .00001) {
      steer = 0;
      frame = requestAnimationFrame(tick);
      return;
    }
    const throttle = Number(held('KeyW', 'ArrowUp')) - Number(held('KeyS', 'ArrowDown'));
    const turn = Number(held('KeyA', 'ArrowLeft')) - Number(held('KeyD', 'ArrowRight'));
    const handbrake = held('ShiftLeft', 'ShiftRight');
    // Split the velocity into the car's own axes. Tyres resist sideways motion
    // unless the handbrake locks the rear, which lets the car slide and spin.
    const fx = Math.sin(yaw), fz = Math.cos(yaw);
    let forward = velocity.x * fx + velocity.y * fz, side = velocity.x * fz - velocity.y * fx;
    const braking = held('Space') || forward * throttle < -.5;
    tail.color.setHex(braking || handbrake ? 0xff5141 : 0xc72825, THREE.LinearSRGBColorSpace);
    const slow = (rate) => { forward -= Math.sign(forward) * Math.min(Math.abs(forward), rate * dt); };
    if (braking) slow(16);
    else if (throttle > 0) forward += 9 * dt * Math.max(0, 1 - forward / 30);
    else if (throttle < 0) forward -= 6 * dt * Math.max(0, 1 + forward / 8);
    slow(.6 + .002 * forward * forward + (handbrake ? 4 : 0));
    side *= Math.exp(-(handbrake ? 1.2 : 14) * dt);
    steer += (turn - steer) * (1 - Math.exp(-(turn ? 6 : 10) * dt));
    const wheel = steer * .6 / (1 + Math.abs(forward) / 7);
    velocity.set(fx * forward + fz * side, fz * forward - fx * side);
    if (velocity.lengthSq() < 1e-4) velocity.set(0, 0);
    yaw += forward * Math.tan(wheel) / 2.48 * (handbrake ? 1.8 : 1) * dt;
    prepare(pos);
    const ground = height(pos.x, pos.z, pos.y, 2);
    if (ground !== undefined) pos.y = ground;
    // Substeps keep tyres from skipping narrow kerbs even at low frame rates.
    // Kerbs jolt the car; walls, water and the map edge stop it.
    const steps = Math.ceil(velocity.length() * dt / .3);
    blocked = false;
    let bump = 0;
    for (let i = 0; i < steps; i++) {
      const x = pos.x + velocity.x * dt / steps, z = pos.z + velocity.y * dt / steps;
      const y = height(x, z, pos.y);
      const dx = Math.sin(yaw), dz = Math.cos(yaw), nose = Math.sign(forward || 1) * 2;
      blocked = y === undefined || [-.85, .85].some(edge => {
        const cx = dx * nose + dz * edge, cz = dz * nose - dx * edge;
        return height(x + cx, z + cz, y, 1.5) === undefined || hitsWall(pos.x + cx, pos.z + cz, x + cx, z + cz, y);
      });
      if (blocked) {
        bump = Math.min(1, velocity.length() / 10);
        velocity.multiplyScalar(-.2);
        break;
      }
      if (Math.abs(y - pos.y) > .05) {
        velocity.multiplyScalar(.88);
        bump = Math.max(bump, .5);
      }
      pos.set(x, y, z);
    }
    updateSound(forward, side, throttle && !braking, handbrake, bump);
    follow(dt);
    frame = requestAnimationFrame(tick);
  }
  function stop() {
    if (!active) return;
    cancelAnimationFrame(frame);
    stopSound();
    keys.clear();
    active = false;
    scene.remove(car);
    controls.enabled = true;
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
    scene.add(car);
    startSound();
    reset();
    last = performance.now();
    frame = requestAnimationFrame(tick);
  }
  button.onclick = () => active ? stop() : begin();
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
  const commands = new Set(['KeyW', 'KeyA', 'KeyS', 'KeyD', 'ArrowUp', 'ArrowLeft', 'ArrowDown', 'ArrowRight',
    'Space', 'ShiftLeft', 'ShiftRight', 'KeyR', 'KeyM', 'Escape']);
  addEventListener('keydown', e => {
    if (!active || !commands.has(e.code)) return;
    e.preventDefault();
    // A minimap drop starts driving outside a click, so wake the audio on the first key.
    audio?.ctx.resume();
    if (e.code === 'Escape') stop();
    else if (e.code === 'KeyR') reset();
    else if (e.code === 'KeyM') {
      if (e.repeat) return;
      muted = !muted;
      startSound();
      follow(0);
    } else keys.add(e.code);
  });
  addEventListener('keyup', e => keys.delete(e.code));
  addEventListener('blur', () => keys.clear());
  return { get active() { return active; }, get heading() { return active ? yaw : undefined; }, stop, teleport, updateGround };
}
